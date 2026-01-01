from fastapi import FastAPI, APIRouter, HTTPException, Query, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
import aiohttp
import asyncio
from contextlib import asynccontextmanager
import bcrypt
import jwt
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']
finnhub_key = os.environ.get('FINNHUB_API_KEY', '')
alpha_vantage_key = os.environ.get('ALPHA_VANTAGE_API_KEY', '')
fmp_api_key = os.environ.get('FMP_API_KEY', '')
quiver_api_key = os.environ.get('QUIVER_API_KEY', '')
jwt_secret = os.environ.get('JWT_SECRET', 'option23_secret_key_2026')
stripe_api_key = os.environ.get('STRIPE_API_KEY', '')

# Admin backdoor credentials
ADMIN_USER_ID = 'celebration23'
ADMIN_PASSWORD = 'k33pwinning2026'

# Subscription price
SUBSCRIPTION_PRICE = 8.99

# Security
security = HTTPBearer(auto_error=False)

client = None
db = None

# Auth Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str = ""

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    subscription_status: str
    is_admin: bool = False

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
    """Fetch congressional trades from QuiverQuant API"""
    if not quiver_api_key:
        logger.warning("QuiverQuant API key not configured")
        return []
    
    trades = []
    headers = {
        'Authorization': f'Token {quiver_api_key}',
        'Accept': 'application/json'
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            # Fetch live congressional trades
            live_url = "https://api.quiverquant.com/beta/live/congresstrading"
            async with session.get(live_url, headers=headers) as response:
                if response.status == 200:
                    live_data = await response.json()
                    if isinstance(live_data, list):
                        trades.extend(live_data)
                    logger.info(f"Fetched {len(live_data) if isinstance(live_data, list) else 0} live trades from QuiverQuant")
                else:
                    error_text = await response.text()
                    logger.error(f"QuiverQuant live API error: {response.status} - {error_text[:200]}")
            
            # Fetch bulk congressional trades for more data
            bulk_url = "https://api.quiverquant.com/beta/bulk/congresstrading"
            async with session.get(bulk_url, headers=headers) as response:
                if response.status == 200:
                    bulk_data = await response.json()
                    if isinstance(bulk_data, list):
                        trades.extend(bulk_data)
                    logger.info(f"Fetched {len(bulk_data) if isinstance(bulk_data, list) else 0} bulk trades from QuiverQuant")
                else:
                    error_text = await response.text()
                    logger.error(f"QuiverQuant bulk API error: {response.status} - {error_text[:200]}")
                    
        return trades
    except Exception as e:
        logger.error(f"Error fetching congressional trades from QuiverQuant: {e}")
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
    """Background task to sync congressional trades from QuiverQuant API"""
    await asyncio.sleep(5)
    
    # Clear old mock data on first sync
    existing_count = await db.trades.count_documents({'source': {'$ne': 'quiverquant'}})
    if existing_count > 0:
        await db.trades.delete_many({'source': {'$ne': 'quiverquant'}})
        logger.info(f"Cleared {existing_count} old trades to replace with live data")
    
    while True:
        try:
            trades_data = await fetch_congressional_trades()
            
            if trades_data:
                new_trades_count = 0
                for trade_data in trades_data[:500]:  # Process up to 500 trades
                    # QuiverQuant API returns different field names for live vs bulk
                    # Live: Representative, Ticker, Transaction, Range, House, Party
                    # Bulk: Name, Ticker, Transaction, Trade_Size_USD, Chamber, Party, District
                    
                    politician_name = trade_data.get('Representative', trade_data.get('Name', ''))
                    if not politician_name:
                        continue
                    
                    # Get party and chamber info
                    party = trade_data.get('Party', '')
                    party_full = 'Democrat' if party == 'D' else 'Republican' if party == 'R' else party
                    chamber = trade_data.get('House', trade_data.get('Chamber', 'Representatives'))
                    district = trade_data.get('District', '').strip()
                    
                    # Format party string
                    party_display = f"{party_full} {chamber}"
                    if district:
                        party_display += f" {district}"
                    
                    # Get ticker symbol
                    ticker = trade_data.get('Ticker', '').upper()
                    if not ticker or ticker in ['N/A', '']:
                        continue
                    
                    # Skip non-stock tickers (government securities, etc.)
                    ticker_type = trade_data.get('TickerType', 'ST')
                    if ticker_type not in ['ST', None, '']:  # ST = Stock
                        continue
                    
                    # Get company name
                    company_name = trade_data.get('Description', trade_data.get('Company', '')) or ''
                    
                    # Get dates
                    transaction_date = trade_data.get('TransactionDate', trade_data.get('Traded', ''))
                    filing_date = trade_data.get('ReportDate', trade_data.get('Filed', transaction_date))
                    
                    # Get transaction type
                    trans_type = str(trade_data.get('Transaction', '')).lower()
                    if 'purchase' in trans_type or 'buy' in trans_type:
                        transaction_type = 'buy'
                    elif 'sale' in trans_type or 'sell' in trans_type:
                        transaction_type = 'sell'
                    elif 'exchange' in trans_type:
                        transaction_type = 'exchange'
                    else:
                        transaction_type = trans_type if trans_type else 'unknown'
                    
                    # Get amount - QuiverQuant uses "Range" for live and "Trade_Size_USD" for bulk
                    amount = trade_data.get('Range', '')
                    if not amount:
                        trade_size = trade_data.get('Trade_Size_USD', trade_data.get('Amount', ''))
                        if trade_size:
                            try:
                                size_float = float(trade_size)
                                if size_float >= 1000000:
                                    amount = f"${size_float/1000000:.1f}M+"
                                elif size_float >= 50000:
                                    amount = f"$50,001 - $100,000"
                                elif size_float >= 15000:
                                    amount = f"$15,001 - $50,000"
                                else:
                                    amount = f"$1,001 - $15,000"
                            except:
                                amount = str(trade_size)
                    
                    trade_doc = {
                        'politician_name': politician_name,
                        'politician_party': party_display,
                        'ticker': ticker,
                        'company_name': company_name,
                        'transaction_date': transaction_date,
                        'filing_date': filing_date,
                        'transaction_type': transaction_type,
                        'amount': amount,
                        'owner': 'Self',
                        'price': 0.0,
                        'synced_at': datetime.now(timezone.utc).isoformat(),
                        'source': 'quiverquant'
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
                
                logger.info(f"Synced {new_trades_count} new congressional trades from QuiverQuant (total processed: {len(trades_data)})")
            else:
                logger.warning("No trades data received from QuiverQuant API")
            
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
    """Force refresh trades from QuiverQuant API"""
    try:
        trades_data = await fetch_congressional_trades()
        
        if not trades_data:
            return {"message": "No trades data received from QuiverQuant API", "new_trades": 0}
        
        new_trades_count = 0
        for trade_data in trades_data[:500]:
            politician_name = trade_data.get('Representative', trade_data.get('Name', ''))
            if not politician_name:
                continue
            
            party = trade_data.get('Party', '')
            party_full = 'Democrat' if party == 'D' else 'Republican' if party == 'R' else party
            chamber = trade_data.get('House', trade_data.get('Chamber', 'Representatives'))
            district = trade_data.get('District', '').strip()
            party_display = f"{party_full} {chamber}"
            if district:
                party_display += f" {district}"
            
            ticker = trade_data.get('Ticker', '').upper()
            if not ticker or ticker in ['N/A', '']:
                continue
            
            ticker_type = trade_data.get('TickerType', 'ST')
            if ticker_type not in ['ST', None, '']:
                continue
            
            company_name = trade_data.get('Description', trade_data.get('Company', '')) or ''
            transaction_date = trade_data.get('TransactionDate', trade_data.get('Traded', ''))
            filing_date = trade_data.get('ReportDate', trade_data.get('Filed', transaction_date))
            
            trans_type = str(trade_data.get('Transaction', '')).lower()
            if 'purchase' in trans_type or 'buy' in trans_type:
                transaction_type = 'buy'
            elif 'sale' in trans_type or 'sell' in trans_type:
                transaction_type = 'sell'
            else:
                transaction_type = trans_type if trans_type else 'unknown'
            
            amount = trade_data.get('Range', '')
            if not amount:
                trade_size = trade_data.get('Trade_Size_USD', trade_data.get('Amount', ''))
                if trade_size:
                    try:
                        size_float = float(trade_size)
                        if size_float >= 50000:
                            amount = f"$50,001 - $100,000"
                        elif size_float >= 15000:
                            amount = f"$15,001 - $50,000"
                        else:
                            amount = f"$1,001 - $15,000"
                    except:
                        amount = str(trade_size)
            
            trade_doc = {
                'politician_name': politician_name,
                'politician_party': party_display,
                'ticker': ticker,
                'company_name': company_name,
                'transaction_date': transaction_date,
                'filing_date': filing_date,
                'transaction_type': transaction_type,
                'amount': amount,
                'owner': 'Self',
                'price': 0.0,
                'synced_at': datetime.now(timezone.utc).isoformat(),
                'source': 'quiverquant'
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
            "message": "Trades refreshed successfully from QuiverQuant API",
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

# Feedback endpoint
class FeedbackCreate(BaseModel):
    message: str
    email: Optional[str] = None

@api_router.post("/feedback")
async def submit_feedback(feedback: FeedbackCreate):
    """Submit user feedback"""
    try:
        feedback_doc = {
            'message': feedback.message,
            'email': feedback.email,
            'submitted_at': datetime.now(timezone.utc).isoformat(),
            'status': 'new'
        }
        
        await db.feedback.insert_one(feedback_doc)
        logger.info(f"New feedback received: {feedback.message[:50]}...")
        
        return {"message": "Feedback submitted successfully", "status": "success"}
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")

@api_router.get("/feedback")
async def get_feedback(limit: int = 50):
    """Get all feedback (admin endpoint)"""
    feedback_list = await db.feedback.find({}, {"_id": 0}).sort('submitted_at', -1).limit(limit).to_list(length=limit)
    return {"feedback": feedback_list, "count": len(feedback_list)}

class FeedbackUpdate(BaseModel):
    status: str

@api_router.patch("/feedback/{submitted_at}")
async def update_feedback(submitted_at: str, update: FeedbackUpdate):
    """Update feedback status"""
    try:
        result = await db.feedback.update_one(
            {'submitted_at': submitted_at},
            {'$set': {'status': update.status}}
        )
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Feedback not found")
        return {"message": "Feedback updated successfully"}
    except Exception as e:
        logger.error(f"Error updating feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to update feedback")

@api_router.delete("/feedback/{submitted_at}")
async def delete_feedback(submitted_at: str):
    """Delete feedback"""
    try:
        result = await db.feedback.delete_one({'submitted_at': submitted_at})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Feedback not found")
        return {"message": "Feedback deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete feedback")

app.include_router(api_router)

@app.on_event("shutdown")
async def shutdown_db_client():
    if client:
        client.close()