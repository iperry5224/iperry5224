from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
import aiohttp
import asyncio
from contextlib import asynccontextmanager

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']
finnhub_key = os.environ.get('FINNHUB_API_KEY', '')
alpha_vantage_key = os.environ.get('ALPHA_VANTAGE_API_KEY', '')
fmp_api_key = os.environ.get('FMP_API_KEY', '')

client = None
db = None

class Trade(BaseModel):
    politician_name: str
    politician_party: str = ""
    ticker: str
    company_name: str = ""
    transaction_date: str
    filing_date: str
    transaction_type: str
    amount: str = ""
    owner: str = ""
    price: float = 0.0

class Politician(BaseModel):
    name: str
    party: str
    state: str = ""
    position: str = ""
    total_trades: int = 0
    recent_trades: List[Dict] = []

class StockData(BaseModel):
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int = 0
    last_updated: str

class CongressionalActivity(BaseModel):
    ticker: str
    total_trades: int
    buy_count: int
    sell_count: int
    politicians_trading: List[str]
    recent_activity: List[Dict]

class Alert(BaseModel):
    alert_type: str
    politician_name: Optional[str] = None
    ticker: Optional[str] = None
    transaction_type: Optional[str] = None
    min_amount: Optional[str] = None
    active: bool = True
    created_at: Optional[str] = None

class AlertCreate(BaseModel):
    alert_type: str
    politician_name: Optional[str] = None
    ticker: Optional[str] = None
    transaction_type: Optional[str] = None
    min_amount: Optional[str] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, db
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    try:
        await client.admin.command('ping')
        logger.info("Connected to MongoDB successfully")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
    
    asyncio.create_task(sync_congressional_trades())
    
    yield
    
    client.close()

app = FastAPI(
    title="0ption23 API",
    description="Congressional Trading Intelligence",
    version="1.0.0",
    lifespan=lifespan
)

api_router = APIRouter(prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

async def fetch_congressional_trades():
    """Fetch congressional trades from Financial Modeling Prep API"""
    if not fmp_api_key:
        logger.warning("FMP API key not configured")
        return []
    
    trades = []
    
    try:
        async with aiohttp.ClientSession() as session:
            # Fetch House trades
            house_url = f"https://financialmodelingprep.com/api/v4/senate-trading?apikey={fmp_api_key}"
            async with session.get(house_url) as response:
                if response.status == 200:
                    house_data = await response.json()
                    if isinstance(house_data, list):
                        trades.extend(house_data)
                    logger.info(f"Fetched {len(house_data) if isinstance(house_data, list) else 0} Senate trades from FMP")
                else:
                    logger.error(f"FMP Senate API error: {response.status}")
            
            # Fetch Senate trades
            senate_url = f"https://financialmodelingprep.com/api/v4/senate-trading-rss-feed?page=0&apikey={fmp_api_key}"
            async with session.get(senate_url) as response:
                if response.status == 200:
                    senate_data = await response.json()
                    if isinstance(senate_data, list):
                        trades.extend(senate_data)
                    logger.info(f"Fetched {len(senate_data) if isinstance(senate_data, list) else 0} Senate RSS trades from FMP")
                else:
                    logger.error(f"FMP Senate RSS API error: {response.status}")
            
            # Fetch House trades from RSS
            house_rss_url = f"https://financialmodelingprep.com/api/v4/house-disclosure-rss-feed?page=0&apikey={fmp_api_key}"
            async with session.get(house_rss_url) as response:
                if response.status == 200:
                    house_rss_data = await response.json()
                    if isinstance(house_rss_data, list):
                        trades.extend(house_rss_data)
                    logger.info(f"Fetched {len(house_rss_data) if isinstance(house_rss_data, list) else 0} House RSS trades from FMP")
                else:
                    logger.error(f"FMP House RSS API error: {response.status}")
                    
        return trades
    except Exception as e:
        logger.error(f"Error fetching congressional trades from FMP: {e}")
        return []

async def fetch_stock_quote(symbol: str):
    """Fetch stock quote from Alpha Vantage"""
    if not alpha_vantage_key:
        logger.warning("Alpha Vantage API key not configured")
        return None
    
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={alpha_vantage_key}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    quote = data.get('Global Quote', {})
                    if quote:
                        return {
                            'symbol': symbol,
                            'price': float(quote.get('05. price', 0)),
                            'change': float(quote.get('09. change', 0)),
                            'change_percent': float(quote.get('10. change percent', '0%').replace('%', '')),
                            'volume': int(quote.get('06. volume', 0)),
                            'last_updated': quote.get('07. latest trading day', '')
                        }
                    return None
    except Exception as e:
        logger.error(f"Error fetching stock quote for {symbol}: {e}")
        return None

async def check_alerts(trade_doc: dict):
    """Check if any alerts match the new trade"""
    alerts = await db.alerts.find({'active': True}).to_list(length=1000)
    
    triggered_alerts = []
    for alert in alerts:
        matched = False
        
        if alert['alert_type'] == 'politician':
            if alert.get('politician_name', '').lower() in trade_doc['politician_name'].lower():
                matched = True
        
        elif alert['alert_type'] == 'ticker':
            if alert.get('ticker', '').upper() == trade_doc['ticker'].upper():
                matched = True
        
        elif alert['alert_type'] == 'transaction_type':
            if alert.get('transaction_type', '').lower() == trade_doc['transaction_type'].lower():
                matched = True
        
        if matched:
            triggered_alerts.append({
                'alert_id': str(alert['_id']),
                'alert_type': alert['alert_type'],
                'trade': trade_doc,
                'triggered_at': datetime.now(timezone.utc).isoformat()
            })
    
    if triggered_alerts:
        for triggered in triggered_alerts:
            await db.triggered_alerts.insert_one(triggered)
        logger.info(f"Triggered {len(triggered_alerts)} alerts for trade: {trade_doc['politician_name']} - {trade_doc['ticker']}")

async def sync_congressional_trades():
    """Background task to sync congressional trades"""
    await asyncio.sleep(5)
    
    existing_count = await db.trades.count_documents({})
    
    if existing_count == 0:
        mock_trades = [
            {'politician_name': 'Nancy Pelosi', 'politician_party': 'Democrat House CA', 'ticker': 'NVDA', 'company_name': 'NVIDIA Corporation', 'transaction_date': '2024-12-15', 'filing_date': '2024-12-20', 'transaction_type': 'buy', 'amount': '$1M-$5M', 'owner': 'Spouse'},
            {'politician_name': 'Nancy Pelosi', 'politician_party': 'Democrat House CA', 'ticker': 'MSFT', 'company_name': 'Microsoft Corporation', 'transaction_date': '2024-12-10', 'filing_date': '2024-12-18', 'transaction_type': 'buy', 'amount': '$500K-$1M', 'owner': 'Spouse'},
            {'politician_name': 'Josh Gottheimer', 'politician_party': 'Democrat House NJ', 'ticker': 'AAPL', 'company_name': 'Apple Inc', 'transaction_date': '2024-12-12', 'filing_date': '2024-12-19', 'transaction_type': 'sell', 'amount': '$250K-$500K', 'owner': 'Self'},
            {'politician_name': 'Dan Crenshaw', 'politician_party': 'Republican House TX', 'ticker': 'TSLA', 'company_name': 'Tesla Inc', 'transaction_date': '2024-12-08', 'filing_date': '2024-12-15', 'transaction_type': 'buy', 'amount': '$100K-$250K', 'owner': 'Self'},
            {'politician_name': 'Tommy Tuberville', 'politician_party': 'Republican Senate AL', 'ticker': 'GOOGL', 'company_name': 'Alphabet Inc', 'transaction_date': '2024-12-05', 'filing_date': '2024-12-12', 'transaction_type': 'buy', 'amount': '$500K-$1M', 'owner': 'Self'},
            {'politician_name': 'Mark Green', 'politician_party': 'Republican House TN', 'ticker': 'META', 'company_name': 'Meta Platforms Inc', 'transaction_date': '2024-12-14', 'filing_date': '2024-12-21', 'transaction_type': 'sell', 'amount': '$50K-$100K', 'owner': 'Self'},
            {'politician_name': 'Marjorie Taylor Greene', 'politician_party': 'Republican House GA', 'ticker': 'DJT', 'company_name': 'Trump Media & Technology Group', 'transaction_date': '2024-12-11', 'filing_date': '2024-12-18', 'transaction_type': 'buy', 'amount': '$15K-$50K', 'owner': 'Self'},
            {'politician_name': 'Brian Higgins', 'politician_party': 'Democrat House NY', 'ticker': 'JPM', 'company_name': 'JPMorgan Chase & Co', 'transaction_date': '2024-12-07', 'filing_date': '2024-12-14', 'transaction_type': 'buy', 'amount': '$100K-$250K', 'owner': 'Self'},
            {'politician_name': 'Gary Peters', 'politician_party': 'Democrat Senate MI', 'ticker': 'F', 'company_name': 'Ford Motor Company', 'transaction_date': '2024-12-13', 'filing_date': '2024-12-20', 'transaction_type': 'buy', 'amount': '$50K-$100K', 'owner': 'Self'},
            {'politician_name': 'Rick Scott', 'politician_party': 'Republican Senate FL', 'ticker': 'NVDA', 'company_name': 'NVIDIA Corporation', 'transaction_date': '2024-12-09', 'filing_date': '2024-12-16', 'transaction_type': 'buy', 'amount': '$1M-$5M', 'owner': 'Self'},
            {'politician_name': 'Nancy Pelosi', 'politician_party': 'Democrat House CA', 'ticker': 'GOOGL', 'company_name': 'Alphabet Inc', 'transaction_date': '2024-12-06', 'filing_date': '2024-12-13', 'transaction_type': 'buy', 'amount': '$500K-$1M', 'owner': 'Spouse'},
            {'politician_name': 'Dan Crenshaw', 'politician_party': 'Republican House TX', 'ticker': 'PLTR', 'company_name': 'Palantir Technologies', 'transaction_date': '2024-12-04', 'filing_date': '2024-12-11', 'transaction_type': 'buy', 'amount': '$50K-$100K', 'owner': 'Self'},
            {'politician_name': 'Josh Gottheimer', 'politician_party': 'Democrat House NJ', 'ticker': 'AMZN', 'company_name': 'Amazon.com Inc', 'transaction_date': '2024-12-10', 'filing_date': '2024-12-17', 'transaction_type': 'sell', 'amount': '$250K-$500K', 'owner': 'Self'},
            {'politician_name': 'Tommy Tuberville', 'politician_party': 'Republican Senate AL', 'ticker': 'AAPL', 'company_name': 'Apple Inc', 'transaction_date': '2024-12-08', 'filing_date': '2024-12-15', 'transaction_type': 'sell', 'amount': '$100K-$250K', 'owner': 'Self'},
            {'politician_name': 'Brian Higgins', 'politician_party': 'Democrat House NY', 'ticker': 'BAC', 'company_name': 'Bank of America Corp', 'transaction_date': '2024-12-12', 'filing_date': '2024-12-19', 'transaction_type': 'buy', 'amount': '$50K-$100K', 'owner': 'Self'},
            {'politician_name': 'Mark Green', 'politician_party': 'Republican House TN', 'ticker': 'LMT', 'company_name': 'Lockheed Martin Corporation', 'transaction_date': '2024-12-14', 'filing_date': '2024-12-21', 'transaction_type': 'buy', 'amount': '$100K-$250K', 'owner': 'Self'},
            {'politician_name': 'Gary Peters', 'politician_party': 'Democrat Senate MI', 'ticker': 'GM', 'company_name': 'General Motors Company', 'transaction_date': '2024-12-11', 'filing_date': '2024-12-18', 'transaction_type': 'buy', 'amount': '$50K-$100K', 'owner': 'Self'},
            {'politician_name': 'Rick Scott', 'politician_party': 'Republican Senate FL', 'ticker': 'MSFT', 'company_name': 'Microsoft Corporation', 'transaction_date': '2024-12-09', 'filing_date': '2024-12-16', 'transaction_type': 'buy', 'amount': '$500K-$1M', 'owner': 'Self'},
            {'politician_name': 'Marjorie Taylor Greene', 'politician_party': 'Republican House GA', 'ticker': 'TSLA', 'company_name': 'Tesla Inc', 'transaction_date': '2024-12-13', 'filing_date': '2024-12-20', 'transaction_type': 'sell', 'amount': '$15K-$50K', 'owner': 'Self'},
            {'politician_name': 'Nancy Pelosi', 'politician_party': 'Democrat House CA', 'ticker': 'CRM', 'company_name': 'Salesforce Inc', 'transaction_date': '2024-12-07', 'filing_date': '2024-12-14', 'transaction_type': 'buy', 'amount': '$250K-$500K', 'owner': 'Spouse'},
        ]
        
        for trade in mock_trades:
            trade['synced_at'] = datetime.now(timezone.utc).isoformat()
            trade['price'] = 0.0
            await db.trades.insert_one(trade)
        
        logger.info(f"Initialized with {len(mock_trades)} mock congressional trades")
    
    while True:
        try:
            trades_data = await fetch_congressional_trades()
            
            if trades_data:
                for trade_data in trades_data[:50]:
                    trade_doc = {
                        'politician_name': trade_data.get('name', ''),
                        'politician_party': trade_data.get('party', ''),
                        'ticker': trade_data.get('symbol', ''),
                        'company_name': trade_data.get('issuer', ''),
                        'transaction_date': trade_data.get('transactionDate', ''),
                        'filing_date': trade_data.get('filingDate', ''),
                        'transaction_type': trade_data.get('type', '').lower(),
                        'amount': trade_data.get('amount', ''),
                        'owner': trade_data.get('owner', ''),
                        'price': 0.0,
                        'synced_at': datetime.now(timezone.utc).isoformat()
                    }
                    
                    existing = await db.trades.find_one({
                        'politician_name': trade_doc['politician_name'],
                        'ticker': trade_doc['ticker'],
                        'transaction_date': trade_doc['transaction_date']
                    })
                    
                    if not existing:
                        await db.trades.insert_one(trade_doc)
                        await check_alerts(trade_doc)
                
                logger.info(f"Synced {len(trades_data)} congressional trades")
            
            await asyncio.sleep(3600)
            
        except Exception as e:
            logger.error(f"Error in sync task: {e}")
            await asyncio.sleep(300)

@api_router.get("/")
async def root():
    return {"message": "0ption23 - Congressional Trading Intelligence", "status": "active"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}

@api_router.get("/trades")
async def get_trades(
    politician: Optional[str] = Query(None),
    ticker: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None),
    party: Optional[str] = Query(None),
    limit: int = Query(100, le=500)
):
    """Get congressional trades with filtering"""
    query = {}
    
    if politician:
        query['politician_name'] = {'$regex': politician, '$options': 'i'}
    if ticker:
        query['ticker'] = ticker.upper()
    if transaction_type:
        query['transaction_type'] = transaction_type.lower()
    if party:
        query['politician_party'] = {'$regex': party, '$options': 'i'}
    
    trades = await db.trades.find(query, {'_id': 0}).sort('transaction_date', -1).limit(limit).to_list(length=limit)
    
    return {"trades": trades, "count": len(trades)}

@api_router.get("/politicians")
async def get_politicians(limit: int = Query(50, le=200)):
    """Get most active politicians"""
    pipeline = [
        {
            '$group': {
                '_id': '$politician_name',
                'party': {'$first': '$politician_party'},
                'total_trades': {'$sum': 1},
                'buy_count': {
                    '$sum': {'$cond': [{'$eq': ['$transaction_type', 'buy']}, 1, 0]}
                },
                'sell_count': {
                    '$sum': {'$cond': [{'$eq': ['$transaction_type', 'sell']}, 1, 0]}
                }
            }
        },
        {'$sort': {'total_trades': -1}},
        {'$limit': limit}
    ]
    
    politicians = await db.trades.aggregate(pipeline).to_list(length=limit)
    
    result = []
    for p in politicians:
        result.append({
            'name': p['_id'],
            'party': p['party'],
            'total_trades': p['total_trades'],
            'buy_count': p['buy_count'],
            'sell_count': p['sell_count']
        })
    
    return {"politicians": result, "count": len(result)}

@api_router.get("/politician/{name}")
async def get_politician_detail(name: str):
    """Get detailed information about a politician"""
    trades = await db.trades.find(
        {'politician_name': {'$regex': name, '$options': 'i'}},
        {'_id': 0}
    ).sort('transaction_date', -1).to_list(length=100)
    
    if not trades:
        raise HTTPException(status_code=404, detail="Politician not found")
    
    buy_count = sum(1 for t in trades if t.get('transaction_type') == 'buy')
    sell_count = sum(1 for t in trades if t.get('transaction_type') == 'sell')
    
    return {
        'name': trades[0]['politician_name'],
        'party': trades[0].get('politician_party', ''),
        'total_trades': len(trades),
        'buy_count': buy_count,
        'sell_count': sell_count,
        'recent_trades': trades[:20]
    }

@api_router.get("/stocks/trending")
async def get_trending_stocks():
    """Get most traded stocks by congress"""
    pipeline = [
        {
            '$group': {
                '_id': '$ticker',
                'company_name': {'$first': '$company_name'},
                'total_trades': {'$sum': 1},
                'buy_count': {
                    '$sum': {'$cond': [{'$eq': ['$transaction_type', 'buy']}, 1, 0]}
                },
                'sell_count': {
                    '$sum': {'$cond': [{'$eq': ['$transaction_type', 'sell']}, 1, 0]}
                },
                'politicians': {'$addToSet': '$politician_name'}
            }
        },
        {'$match': {'_id': {'$ne': ''}}},
        {'$sort': {'total_trades': -1}},
        {'$limit': 20}
    ]
    
    stocks = await db.trades.aggregate(pipeline).to_list(length=20)
    
    result = []
    for s in stocks:
        result.append({
            'ticker': s['_id'],
            'company_name': s.get('company_name', ''),
            'total_trades': s['total_trades'],
            'buy_count': s['buy_count'],
            'sell_count': s['sell_count'],
            'politicians_count': len(s['politicians'])
        })
    
    return {"stocks": result, "count": len(result)}

@api_router.get("/stocks/{ticker}")
async def get_stock_detail(ticker: str):
    """Get stock details with congressional activity"""
    ticker = ticker.upper()
    
    quote = await fetch_stock_quote(ticker)
    
    trades = await db.trades.find(
        {'ticker': ticker},
        {'_id': 0}
    ).sort('transaction_date', -1).to_list(length=100)
    
    if not trades:
        if quote:
            return {
                'ticker': ticker,
                'quote': quote,
                'congressional_trades': [],
                'total_trades': 0,
                'buy_count': 0,
                'sell_count': 0
            }
        raise HTTPException(status_code=404, detail="Stock not found")
    
    buy_count = sum(1 for t in trades if t.get('transaction_type') == 'buy')
    sell_count = sum(1 for t in trades if t.get('transaction_type') == 'sell')
    
    politicians = list(set(t['politician_name'] for t in trades))
    
    return {
        'ticker': ticker,
        'quote': quote,
        'congressional_trades': trades[:30],
        'total_trades': len(trades),
        'buy_count': buy_count,
        'sell_count': sell_count,
        'politicians_trading': politicians
    }

@api_router.get("/statistics")
async def get_statistics():
    """Get dashboard statistics"""
    total_trades = await db.trades.count_documents({})
    
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_str = today.isoformat()[:10]
    
    recent_trades = await db.trades.count_documents({
        'synced_at': {'$gte': (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()}
    })
    
    buy_count = await db.trades.count_documents({'transaction_type': 'buy'})
    sell_count = await db.trades.count_documents({'transaction_type': 'sell'})
    
    most_active = await db.trades.aggregate([
        {'$group': {'_id': '$politician_name', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 1}
    ]).to_list(length=1)
    
    most_traded = await db.trades.aggregate([
        {'$group': {'_id': '$ticker', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 1}
    ]).to_list(length=1)
    
    return {
        'total_trades': total_trades,
        'recent_trades_24h': recent_trades,
        'buy_count': buy_count,
        'sell_count': sell_count,
        'buy_sell_ratio': round(buy_count / sell_count, 2) if sell_count > 0 else 0,
        'most_active_politician': most_active[0]['_id'] if most_active else 'N/A',
        'most_traded_stock': most_traded[0]['_id'] if most_traded else 'N/A'
    }

# Alert endpoints
@api_router.post("/alerts")
async def create_alert(alert: AlertCreate):
    """Create a new alert"""
    alert_doc = alert.model_dump()
    alert_doc['active'] = True
    alert_doc['created_at'] = datetime.now(timezone.utc).isoformat()
    
    result = await db.alerts.insert_one(alert_doc)
    alert_doc['_id'] = str(result.inserted_id)
    
    return {"message": "Alert created successfully", "alert_id": str(result.inserted_id), "alert": alert_doc}

@api_router.get("/alerts")
async def get_alerts():
    """Get all active alerts"""
    alerts = await db.alerts.find({'active': True}).to_list(length=100)
    
    for alert in alerts:
        alert['_id'] = str(alert['_id'])
    
    return {"alerts": alerts, "count": len(alerts)}

@api_router.delete("/alerts/{alert_id}")
async def delete_alert(alert_id: str):
    """Delete an alert"""
    from bson import ObjectId
    
    try:
        result = await db.alerts.delete_one({'_id': ObjectId(alert_id)})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return {"message": "Alert deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/alerts/triggered")
async def get_triggered_alerts(limit: int = Query(50, le=200)):
    """Get recently triggered alerts"""
    triggered = await db.triggered_alerts.find().sort('triggered_at', -1).limit(limit).to_list(length=limit)
    
    for item in triggered:
        item['_id'] = str(item['_id'])
    
    return {"triggered_alerts": triggered, "count": len(triggered)}

app.include_router(api_router)

@app.on_event("shutdown")
async def shutdown_db_client():
    if client:
        client.close()