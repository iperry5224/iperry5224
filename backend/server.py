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
    """Background task to sync congressional trades from FMP API"""
    await asyncio.sleep(5)
    
    while True:
        try:
            trades_data = await fetch_congressional_trades()
            
            if trades_data:
                new_trades_count = 0
                for trade_data in trades_data[:200]:  # Process up to 200 trades
                    # FMP API returns different field names - normalize them
                    politician_name = (
                        trade_data.get('firstName', '') + ' ' + trade_data.get('lastName', '')
                    ).strip() or trade_data.get('representative', '') or trade_data.get('senator', '')
                    
                    # Determine party
                    party = trade_data.get('party', '')
                    state = trade_data.get('state', trade_data.get('district', ''))
                    chamber = 'Senate' if 'senator' in str(trade_data).lower() or 'senate' in str(trade_data.get('type', '')).lower() else 'House'
                    party_full = f"{party} {chamber} {state}".strip()
                    
                    # Get ticker symbol
                    ticker = trade_data.get('symbol', trade_data.get('ticker', '')).upper()
                    if not ticker or not politician_name:
                        continue
                    
                    # Get company name
                    company_name = trade_data.get('assetDescription', trade_data.get('asset', trade_data.get('companyName', '')))
                    
                    # Get dates
                    transaction_date = trade_data.get('transactionDate', trade_data.get('dateRecieved', ''))
                    filing_date = trade_data.get('disclosureDate', trade_data.get('dateRecieved', transaction_date))
                    
                    # Get transaction type - FMP uses different formats
                    trans_type = trade_data.get('type', trade_data.get('transactionType', '')).lower()
                    if 'purchase' in trans_type or 'buy' in trans_type:
                        transaction_type = 'buy'
                    elif 'sale' in trans_type or 'sell' in trans_type:
                        transaction_type = 'sell'
                    elif 'exchange' in trans_type:
                        transaction_type = 'exchange'
                    else:
                        transaction_type = trans_type.split()[0] if trans_type else 'unknown'
                    
                    # Get amount
                    amount = trade_data.get('amount', trade_data.get('amountRange', ''))
                    if isinstance(amount, (int, float)):
                        if amount >= 1000000:
                            amount = f"${amount/1000000:.1f}M+"
                        elif amount >= 1000:
                            amount = f"${amount/1000:.0f}K+"
                        else:
                            amount = f"${amount}"
                    
                    # Get owner
                    owner = trade_data.get('owner', 'Self')
                    
                    trade_doc = {
                        'politician_name': politician_name,
                        'politician_party': party_full,
                        'ticker': ticker,
                        'company_name': company_name,
                        'transaction_date': transaction_date,
                        'filing_date': filing_date,
                        'transaction_type': transaction_type,
                        'amount': amount,
                        'owner': owner,
                        'price': 0.0,
                        'synced_at': datetime.now(timezone.utc).isoformat(),
                        'source': 'fmp'
                    }
                    
                    # Check if trade already exists
                    existing = await db.trades.find_one({
                        'politician_name': trade_doc['politician_name'],
                        'ticker': trade_doc['ticker'],
                        'transaction_date': trade_doc['transaction_date'],
                        'transaction_type': trade_doc['transaction_type']
                    })
                    
                    if not existing:
                        await db.trades.insert_one(trade_doc)
                        await check_alerts(trade_doc)
                        new_trades_count += 1
                
                logger.info(f"Synced {new_trades_count} new congressional trades from FMP (total processed: {len(trades_data)})")
            else:
                logger.warning("No trades data received from FMP API")
            
            # Sync every 30 minutes
            await asyncio.sleep(1800)
            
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

@api_router.post("/refresh-trades")
async def refresh_trades():
    """Force refresh trades from FMP API"""
    try:
        trades_data = await fetch_congressional_trades()
        
        if not trades_data:
            return {"message": "No trades data received from FMP API", "new_trades": 0}
        
        new_trades_count = 0
        for trade_data in trades_data[:200]:
            politician_name = (
                trade_data.get('firstName', '') + ' ' + trade_data.get('lastName', '')
            ).strip() or trade_data.get('representative', '') or trade_data.get('senator', '')
            
            party = trade_data.get('party', '')
            state = trade_data.get('state', trade_data.get('district', ''))
            chamber = 'Senate' if 'senator' in str(trade_data).lower() or 'senate' in str(trade_data.get('type', '')).lower() else 'House'
            party_full = f"{party} {chamber} {state}".strip()
            
            ticker = trade_data.get('symbol', trade_data.get('ticker', '')).upper()
            if not ticker or not politician_name:
                continue
            
            company_name = trade_data.get('assetDescription', trade_data.get('asset', trade_data.get('companyName', '')))
            transaction_date = trade_data.get('transactionDate', trade_data.get('dateRecieved', ''))
            filing_date = trade_data.get('disclosureDate', trade_data.get('dateRecieved', transaction_date))
            
            trans_type = trade_data.get('type', trade_data.get('transactionType', '')).lower()
            if 'purchase' in trans_type or 'buy' in trans_type:
                transaction_type = 'buy'
            elif 'sale' in trans_type or 'sell' in trans_type:
                transaction_type = 'sell'
            elif 'exchange' in trans_type:
                transaction_type = 'exchange'
            else:
                transaction_type = trans_type.split()[0] if trans_type else 'unknown'
            
            amount = trade_data.get('amount', trade_data.get('amountRange', ''))
            if isinstance(amount, (int, float)):
                if amount >= 1000000:
                    amount = f"${amount/1000000:.1f}M+"
                elif amount >= 1000:
                    amount = f"${amount/1000:.0f}K+"
                else:
                    amount = f"${amount}"
            
            owner = trade_data.get('owner', 'Self')
            
            trade_doc = {
                'politician_name': politician_name,
                'politician_party': party_full,
                'ticker': ticker,
                'company_name': company_name,
                'transaction_date': transaction_date,
                'filing_date': filing_date,
                'transaction_type': transaction_type,
                'amount': amount,
                'owner': owner,
                'price': 0.0,
                'synced_at': datetime.now(timezone.utc).isoformat(),
                'source': 'fmp'
            }
            
            existing = await db.trades.find_one({
                'politician_name': trade_doc['politician_name'],
                'ticker': trade_doc['ticker'],
                'transaction_date': trade_doc['transaction_date'],
                'transaction_type': trade_doc['transaction_type']
            })
            
            if not existing:
                await db.trades.insert_one(trade_doc)
                new_trades_count += 1
        
        return {
            "message": "Trades refreshed successfully from FMP API",
            "new_trades": new_trades_count,
            "total_processed": len(trades_data)
        }
    except Exception as e:
        logger.error(f"Error refreshing trades: {e}")
        raise HTTPException(status_code=500, detail=str(e))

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