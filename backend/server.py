from fastapi import FastAPI, APIRouter, HTTPException, Query, Request, Depends, WebSocket, WebSocketDisconnect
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
import secrets
from bson import ObjectId
import json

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

# Email mock mode (set to False when real email is configured)
EMAIL_MOCK_MODE = True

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

# Colleagues & Chat Models
class ColleagueRequest(BaseModel):
    to_username: str

class ColleagueResponse(BaseModel):
    request_id: str
    action: str  # 'accept' or 'decline'

class MessageCreate(BaseModel):
    to_user_id: str
    content: str

class VisibilityUpdate(BaseModel):
    is_invisible: bool

# WebSocket Connection Manager for real-time chat
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_status: Dict[str, Dict] = {}  # {user_id: {online: bool, last_seen: datetime, invisible: bool}}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.user_status[user_id] = {
            "online": True,
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "invisible": False
        }
        # Broadcast online status to colleagues
        await self.broadcast_status(user_id, True)
    
    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        if user_id in self.user_status:
            self.user_status[user_id]["online"] = False
            self.user_status[user_id]["last_seen"] = datetime.now(timezone.utc).isoformat()
    
    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].send_json(message)
            except:
                pass
    
    async def broadcast_status(self, user_id: str, online: bool):
        # Get user's colleagues and notify them
        if db is not None:
            colleagues = await db.colleagues.find({
                "$or": [{"user_id": user_id}, {"colleague_id": user_id}]
            }).to_list(1000)
            
            for col in colleagues:
                colleague_id = col["colleague_id"] if col["user_id"] == user_id else col["user_id"]
                if colleague_id in self.active_connections:
                    # Check if user is invisible
                    is_invisible = self.user_status.get(user_id, {}).get("invisible", False)
                    await self.send_personal_message({
                        "type": "status_update",
                        "user_id": user_id,
                        "online": False if is_invisible else online
                    }, colleague_id)
    
    def get_user_status(self, user_id: str) -> Dict:
        return self.user_status.get(user_id, {"online": False, "last_seen": None, "invisible": False})
    
    def set_invisible(self, user_id: str, invisible: bool):
        if user_id in self.user_status:
            self.user_status[user_id]["invisible"] = invisible

manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, db
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    try:
        await client.admin.command('ping')
        logger.info("Connected to MongoDB successfully")
        
        # Create indexes for chat collections
        await db.colleague_requests.create_index([("from_user_id", 1), ("to_user_id", 1)])
        await db.colleagues.create_index([("user_id", 1), ("colleague_id", 1)])
        await db.messages.create_index([("from_user_id", 1), ("to_user_id", 1)])
        await db.messages.create_index("created_at")
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
    
    asyncio.create_task(sync_congressional_trades())
    asyncio.create_task(cleanup_old_messages())
    
    yield
    
    client.close()

async def cleanup_old_messages():
    """Delete messages older than 30 days"""
    while True:
        try:
            if db is not None:
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
                result = await db.messages.delete_many({"created_at": {"$lt": cutoff_date.isoformat()}})
                if result.deleted_count > 0:
                    logger.info(f"Cleaned up {result.deleted_count} old messages")
        except Exception as e:
            logger.error(f"Error cleaning up old messages: {e}")
        await asyncio.sleep(86400)  # Run once per day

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

# ============ AUTHENTICATION ============

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, email: str, is_admin: bool = False) -> str:
    """Create a JWT token"""
    payload = {
        'user_id': user_id,
        'email': email,
        'is_admin': is_admin,
        'exp': datetime.now(timezone.utc) + timedelta(days=30)
    }
    return jwt.encode(payload, jwt_secret, algorithm='HS256')

def decode_token(token: str) -> Optional[Dict]:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, jwt_secret, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[Dict]:
    """Get current user from JWT token"""
    if not credentials:
        return None
    
    payload = decode_token(credentials.credentials)
    if not payload:
        return None
    
    # Check if admin backdoor
    if payload.get('is_admin') and payload.get('email') == ADMIN_USER_ID:
        return {
            'id': 'admin',
            'email': ADMIN_USER_ID,
            'name': 'Admin',
            'subscription_status': 'active',
            'is_admin': True
        }
    
    # Get user from database
    user = await db.users.find_one({'_id': ObjectId(payload['user_id'])})
    if not user:
        return None
    
    return {
        'id': str(user['_id']),
        'email': user['email'],
        'name': user.get('name', ''),
        'subscription_status': user.get('subscription_status', 'inactive'),
        'is_admin': user.get('is_admin', False),
        'email_verified': user.get('email_verified', False)
    }

@api_router.post("/auth/register")
async def register(user_data: UserRegister):
    """Register a new user"""
    # Check if email already exists
    existing = await db.users.find_one({'email': user_data.email.lower()})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate verification token
    verification_token = secrets.token_urlsafe(32)
    
    # Create user
    user_doc = {
        'email': user_data.email.lower(),
        'password_hash': hash_password(user_data.password),
        'name': user_data.name,
        'subscription_status': 'inactive',
        'is_admin': False,
        'email_verified': False,
        'verification_token': verification_token,
        'verification_token_expires': (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
        'created_at': datetime.now(timezone.utc).isoformat()
    }
    
    result = await db.users.insert_one(user_doc)
    user_id = str(result.inserted_id)
    
    # Create token
    token = create_token(user_id, user_data.email.lower())
    
    # In mock mode, return the verification token for testing
    response = {
        'message': 'Registration successful. Please verify your email.',
        'token': token,
        'user': {
            'id': user_id,
            'email': user_data.email.lower(),
            'name': user_data.name,
            'subscription_status': 'inactive',
            'is_admin': False,
            'email_verified': False
        }
    }
    
    if EMAIL_MOCK_MODE:
        response['verification_token'] = verification_token
        response['mock_verification_link'] = f"/verify-email?token={verification_token}"
        logger.info(f"[MOCK EMAIL] Verification token for {user_data.email}: {verification_token}")
    
    return response

@api_router.post("/auth/verify-email")
async def verify_email(token: str):
    """Verify user email with token"""
    user = await db.users.find_one({'verification_token': token})
    
    if not user:
        raise HTTPException(status_code=400, detail="Invalid verification token")
    
    # Check if token expired
    expires = datetime.fromisoformat(user['verification_token_expires'].replace('Z', '+00:00'))
    if datetime.now(timezone.utc) > expires:
        raise HTTPException(status_code=400, detail="Verification token has expired")
    
    # Mark email as verified
    await db.users.update_one(
        {'_id': user['_id']},
        {
            '$set': {'email_verified': True},
            '$unset': {'verification_token': '', 'verification_token_expires': ''}
        }
    )
    
    return {'message': 'Email verified successfully'}

@api_router.post("/auth/resend-verification")
async def resend_verification(current_user: Dict = Depends(get_current_user)):
    """Resend verification email"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if current_user.get('email_verified'):
        raise HTTPException(status_code=400, detail="Email already verified")
    
    # Generate new verification token
    verification_token = secrets.token_urlsafe(32)
    
    await db.users.update_one(
        {'_id': ObjectId(current_user['id'])},
        {
            '$set': {
                'verification_token': verification_token,
                'verification_token_expires': (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
            }
        }
    )
    
    response = {'message': 'Verification email sent'}
    
    if EMAIL_MOCK_MODE:
        response['verification_token'] = verification_token
        response['mock_verification_link'] = f"/verify-email?token={verification_token}"
        logger.info(f"[MOCK EMAIL] New verification token for {current_user['email']}: {verification_token}")
    
    return response

# ============ FORGOT PASSWORD ============

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

@api_router.post("/auth/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    """Request password reset"""
    user = await db.users.find_one({'email': request.email.lower()})
    
    # Always return success to prevent email enumeration
    response = {'message': 'If an account exists with this email, a reset link has been sent.'}
    
    if user:
        # Generate reset token
        reset_token = secrets.token_urlsafe(32)
        
        await db.users.update_one(
            {'_id': user['_id']},
            {
                '$set': {
                    'reset_token': reset_token,
                    'reset_token_expires': (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
                }
            }
        )
        
        if EMAIL_MOCK_MODE:
            response['reset_token'] = reset_token
            response['mock_reset_link'] = f"/reset-password?token={reset_token}"
            logger.info(f"[MOCK EMAIL] Password reset token for {request.email}: {reset_token}")
    
    return response

@api_router.post("/auth/reset-password")
async def reset_password(request: ResetPasswordRequest):
    """Reset password with token"""
    user = await db.users.find_one({'reset_token': request.token})
    
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    
    # Check if token expired
    expires = datetime.fromisoformat(user['reset_token_expires'].replace('Z', '+00:00'))
    if datetime.now(timezone.utc) > expires:
        raise HTTPException(status_code=400, detail="Reset token has expired")
    
    if len(request.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    # Update password
    await db.users.update_one(
        {'_id': user['_id']},
        {
            '$set': {'password_hash': hash_password(request.new_password)},
            '$unset': {'reset_token': '', 'reset_token_expires': ''}
        }
    )
    
    return {'message': 'Password reset successfully'}

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    """Login user"""
    # Check for admin backdoor
    if credentials.email == ADMIN_USER_ID and credentials.password == ADMIN_PASSWORD:
        token = create_token('admin', ADMIN_USER_ID, is_admin=True)
        return {
            'message': 'Admin login successful',
            'token': token,
            'user': {
                'id': 'admin',
                'email': ADMIN_USER_ID,
                'name': 'Admin',
                'subscription_status': 'active',
                'is_admin': True
            }
        }
    
    # Regular user login
    user = await db.users.find_one({'email': credentials.email.lower()})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    user_id = str(user['_id'])
    token = create_token(user_id, user['email'], user.get('is_admin', False))
    
    return {
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user_id,
            'email': user['email'],
            'name': user.get('name', ''),
            'subscription_status': user.get('subscription_status', 'inactive'),
            'is_admin': user.get('is_admin', False)
        }
    }

@api_router.get("/auth/me")
async def get_me(current_user: Dict = Depends(get_current_user)):
    """Get current user info"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return current_user

# ============ STRIPE SUBSCRIPTION ============

from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionRequest

@api_router.post("/subscription/checkout")
async def create_checkout_session(request: Request, current_user: Dict = Depends(get_current_user)):
    """Create Stripe checkout session for subscription"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if current_user.get('subscription_status') == 'active':
        raise HTTPException(status_code=400, detail="Already subscribed")
    
    # Get the host URL from request
    host_url = str(request.base_url).rstrip('/')
    webhook_url = f"{host_url}/api/webhook/stripe"
    
    # Initialize Stripe
    stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=webhook_url)
    
    # Create checkout request
    checkout_request = CheckoutSessionRequest(
        amount=SUBSCRIPTION_PRICE,
        currency="usd",
        success_url=f"{host_url.replace('/api', '').replace(':8001', ':3000')}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{host_url.replace('/api', '').replace(':8001', ':3000')}/subscription/cancel",
        metadata={
            'user_id': current_user['id'],
            'email': current_user['email'],
            'type': 'subscription'
        }
    )
    
    session = await stripe_checkout.create_checkout_session(checkout_request)
    
    # Create payment transaction record
    await db.payment_transactions.insert_one({
        'session_id': session.session_id,
        'user_id': current_user['id'],
        'email': current_user['email'],
        'amount': SUBSCRIPTION_PRICE,
        'currency': 'usd',
        'payment_status': 'pending',
        'created_at': datetime.now(timezone.utc).isoformat()
    })
    
    return {
        'checkout_url': session.url,
        'session_id': session.session_id
    }

@api_router.get("/subscription/status/{session_id}")
async def check_subscription_status(session_id: str, current_user: Dict = Depends(get_current_user)):
    """Check status of subscription payment"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    host_url = "https://placeholder.com"  # Webhook URL not needed for status check
    stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=host_url)
    
    try:
        status = await stripe_checkout.get_checkout_status(session_id)
        
        # Update transaction record
        await db.payment_transactions.update_one(
            {'session_id': session_id},
            {'$set': {
                'payment_status': status.payment_status,
                'status': status.status,
                'updated_at': datetime.now(timezone.utc).isoformat()
            }}
        )
        
        # If payment successful, activate subscription
        if status.payment_status == 'paid':
            # Check if already processed
            transaction = await db.payment_transactions.find_one({'session_id': session_id})
            if transaction and not transaction.get('processed'):
                # Update user subscription status
                if current_user['id'] != 'admin':
                    await db.users.update_one(
                        {'_id': ObjectId(current_user['id'])},
                        {'$set': {
                            'subscription_status': 'active',
                            'subscription_started_at': datetime.now(timezone.utc).isoformat()
                        }}
                    )
                
                # Mark transaction as processed
                await db.payment_transactions.update_one(
                    {'session_id': session_id},
                    {'$set': {'processed': True}}
                )
        
        return {
            'status': status.status,
            'payment_status': status.payment_status,
            'amount_total': status.amount_total,
            'currency': status.currency
        }
    except Exception as e:
        logger.error(f"Error checking subscription status: {e}")
        raise HTTPException(status_code=500, detail="Failed to check payment status")

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    try:
        body = await request.body()
        signature = request.headers.get("Stripe-Signature")
        
        host_url = str(request.base_url).rstrip('/')
        webhook_url = f"{host_url}/api/webhook/stripe"
        stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=webhook_url)
        
        webhook_response = await stripe_checkout.handle_webhook(body, signature)
        
        logger.info(f"Webhook received: {webhook_response.event_type}")
        
        if webhook_response.payment_status == 'paid':
            # Update transaction and user
            transaction = await db.payment_transactions.find_one({'session_id': webhook_response.session_id})
            if transaction and not transaction.get('processed'):
                user_id = webhook_response.metadata.get('user_id')
                if user_id and user_id != 'admin':
                    try:
                        await db.users.update_one(
                            {'_id': ObjectId(user_id)},
                            {'$set': {'subscription_status': 'active'}}
                        )
                    except:
                        pass
                
                await db.payment_transactions.update_one(
                    {'session_id': webhook_response.session_id},
                    {'$set': {'processed': True, 'payment_status': 'paid'}}
                )
        
        return {"status": "received"}
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return {"status": "error", "message": str(e)}

@api_router.post("/subscription/cancel")
async def cancel_subscription(current_user: Dict = Depends(get_current_user)):
    """Cancel user subscription"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if current_user.get('is_admin'):
        raise HTTPException(status_code=400, detail="Admin accounts cannot be cancelled")
    
    if current_user.get('subscription_status') != 'active':
        raise HTTPException(status_code=400, detail="No active subscription to cancel")
    
    # Update user subscription status
    await db.users.update_one(
        {'_id': ObjectId(current_user['id'])},
        {
            '$set': {
                'subscription_status': 'cancelled',
                'subscription_cancelled_at': datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    # Log the cancellation
    await db.subscription_events.insert_one({
        'user_id': current_user['id'],
        'email': current_user['email'],
        'event_type': 'cancelled',
        'created_at': datetime.now(timezone.utc).isoformat()
    })
    
    logger.info(f"Subscription cancelled for user: {current_user['email']}")
    
    return {
        'message': 'Subscription cancelled successfully',
        'subscription_status': 'cancelled'
    }

@api_router.post("/subscription/reactivate")
async def reactivate_subscription(request: Request, current_user: Dict = Depends(get_current_user)):
    """Reactivate a cancelled subscription"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if current_user.get('subscription_status') == 'active':
        raise HTTPException(status_code=400, detail="Subscription is already active")
    
    # Redirect to checkout for new payment
    host_url = str(request.base_url).rstrip('/')
    webhook_url = f"{host_url}/api/webhook/stripe"
    
    stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=webhook_url)
    
    checkout_request = CheckoutSessionRequest(
        amount=SUBSCRIPTION_PRICE,
        currency="usd",
        success_url=f"{host_url.replace('/api', '').replace(':8001', ':3000')}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{host_url.replace('/api', '').replace(':8001', ':3000')}/subscription/cancel",
        metadata={
            'user_id': current_user['id'],
            'email': current_user['email'],
            'type': 'reactivation'
        }
    )
    
    session = await stripe_checkout.create_checkout_session(checkout_request)
    
    return {
        'checkout_url': session.url,
        'session_id': session.session_id
    }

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

# ==================== COLLEAGUES & CHAT ENDPOINTS ====================

@api_router.get("/users/search")
async def search_users(username: str = Query(..., min_length=1), current_user: Dict = Depends(get_current_user)):
    """Search users by username (only visible users)"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Search for users by name (case-insensitive), excluding invisible users and current user
        users = await db.users.find({
            "name": {"$regex": username, "$options": "i"},
            "id": {"$ne": current_user["id"]},
            "$or": [
                {"is_invisible": {"$exists": False}},
                {"is_invisible": False}
            ]
        }, {"_id": 0, "id": 1, "name": 1}).limit(20).to_list(20)
        
        # Add connection status for each user
        for user in users:
            # Check if already colleagues
            existing = await db.colleagues.find_one({
                "$or": [
                    {"user_id": current_user["id"], "colleague_id": user["id"]},
                    {"user_id": user["id"], "colleague_id": current_user["id"]}
                ]
            })
            user["is_colleague"] = existing is not None
            
            # Check if request pending
            pending = await db.colleague_requests.find_one({
                "$or": [
                    {"from_user_id": current_user["id"], "to_user_id": user["id"], "status": "pending"},
                    {"from_user_id": user["id"], "to_user_id": current_user["id"], "status": "pending"}
                ]
            })
            user["request_pending"] = pending is not None
            user["request_sent_by_me"] = pending["from_user_id"] == current_user["id"] if pending else False
        
        return {"users": users}
    except Exception as e:
        logger.error(f"Error searching users: {e}")
        raise HTTPException(status_code=500, detail="Failed to search users")

@api_router.post("/colleagues/request")
async def send_colleague_request(request: ColleagueRequest, current_user: Dict = Depends(get_current_user)):
    """Send a colleague request to another user"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Find the target user by username
        target_user = await db.users.find_one({"name": request.to_username}, {"_id": 0, "id": 1, "name": 1})
        if not target_user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if target_user["id"] == current_user["id"]:
            raise HTTPException(status_code=400, detail="Cannot send request to yourself")
        
        # Check if already colleagues
        existing = await db.colleagues.find_one({
            "$or": [
                {"user_id": current_user["id"], "colleague_id": target_user["id"]},
                {"user_id": target_user["id"], "colleague_id": current_user["id"]}
            ]
        })
        if existing:
            raise HTTPException(status_code=400, detail="Already colleagues")
        
        # Check if request already pending
        pending = await db.colleague_requests.find_one({
            "from_user_id": current_user["id"],
            "to_user_id": target_user["id"],
            "status": "pending"
        })
        if pending:
            raise HTTPException(status_code=400, detail="Request already pending")
        
        # Create the request
        request_doc = {
            "id": str(secrets.token_hex(8)),
            "from_user_id": current_user["id"],
            "from_username": current_user.get("name", current_user["email"]),
            "to_user_id": target_user["id"],
            "to_username": target_user["name"],
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.colleague_requests.insert_one(request_doc)
        
        # Send real-time notification if user is online
        await manager.send_personal_message({
            "type": "colleague_request",
            "request": {
                "id": request_doc["id"],
                "from_user_id": current_user["id"],
                "from_username": current_user.get("name", current_user["email"]),
                "created_at": request_doc["created_at"]
            }
        }, target_user["id"])
        
        return {"message": "Colleague request sent", "request_id": request_doc["id"]}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending colleague request: {e}")
        raise HTTPException(status_code=500, detail="Failed to send request")

@api_router.get("/colleagues/requests")
async def get_colleague_requests(current_user: Dict = Depends(get_current_user)):
    """Get pending colleague requests for current user"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        requests = await db.colleague_requests.find({
            "to_user_id": current_user["id"],
            "status": "pending"
        }, {"_id": 0}).sort("created_at", -1).to_list(100)
        
        return {"requests": requests, "count": len(requests)}
    except Exception as e:
        logger.error(f"Error getting colleague requests: {e}")
        raise HTTPException(status_code=500, detail="Failed to get requests")

@api_router.post("/colleagues/respond")
async def respond_to_request(response: ColleagueResponse, current_user: Dict = Depends(get_current_user)):
    """Accept or decline a colleague request"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Find the request
        request = await db.colleague_requests.find_one({
            "id": response.request_id,
            "to_user_id": current_user["id"],
            "status": "pending"
        })
        if not request:
            raise HTTPException(status_code=404, detail="Request not found")
        
        if response.action == "accept":
            # Create colleague relationship
            colleague_doc = {
                "id": str(secrets.token_hex(8)),
                "user_id": request["from_user_id"],
                "user_name": request["from_username"],
                "colleague_id": current_user["id"],
                "colleague_name": current_user.get("name", current_user["email"]),
                "connected_at": datetime.now(timezone.utc).isoformat()
            }
            await db.colleagues.insert_one(colleague_doc)
            
            # Notify the requester
            await manager.send_personal_message({
                "type": "request_accepted",
                "colleague": {
                    "id": current_user["id"],
                    "name": current_user.get("name", current_user["email"])
                }
            }, request["from_user_id"])
        
        # Update request status
        await db.colleague_requests.update_one(
            {"id": response.request_id},
            {"$set": {"status": response.action + "ed"}}
        )
        
        return {"message": f"Request {response.action}ed"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error responding to request: {e}")
        raise HTTPException(status_code=500, detail="Failed to respond to request")

@api_router.get("/colleagues")
async def get_colleagues(current_user: Dict = Depends(get_current_user)):
    """Get list of colleagues for current user"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Find all colleague relationships
        colleague_docs = await db.colleagues.find({
            "$or": [
                {"user_id": current_user["id"]},
                {"colleague_id": current_user["id"]}
            ]
        }, {"_id": 0}).to_list(1000)
        
        colleagues = []
        for doc in colleague_docs:
            # Determine which user is the colleague
            if doc["user_id"] == current_user["id"]:
                colleague_id = doc["colleague_id"]
                colleague_name = doc["colleague_name"]
            else:
                colleague_id = doc["user_id"]
                colleague_name = doc["user_name"]
            
            # Get online status
            status = manager.get_user_status(colleague_id)
            
            # Get unread message count
            unread = await db.messages.count_documents({
                "from_user_id": colleague_id,
                "to_user_id": current_user["id"],
                "read": False
            })
            
            colleagues.append({
                "id": colleague_id,
                "name": colleague_name,
                "online": status["online"] and not status.get("invisible", False),
                "last_seen": status["last_seen"],
                "unread_count": unread,
                "connected_at": doc["connected_at"]
            })
        
        return {"colleagues": colleagues}
    except Exception as e:
        logger.error(f"Error getting colleagues: {e}")
        raise HTTPException(status_code=500, detail="Failed to get colleagues")

@api_router.delete("/colleagues/{colleague_id}")
async def remove_colleague(colleague_id: str, current_user: Dict = Depends(get_current_user)):
    """Remove a colleague connection"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        result = await db.colleagues.delete_one({
            "$or": [
                {"user_id": current_user["id"], "colleague_id": colleague_id},
                {"user_id": colleague_id, "colleague_id": current_user["id"]}
            ]
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Colleague not found")
        
        # Optionally delete messages between them
        await db.messages.delete_many({
            "$or": [
                {"from_user_id": current_user["id"], "to_user_id": colleague_id},
                {"from_user_id": colleague_id, "to_user_id": current_user["id"]}
            ]
        })
        
        return {"message": "Colleague removed"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing colleague: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove colleague")

@api_router.get("/messages/{colleague_id}")
async def get_messages(colleague_id: str, current_user: Dict = Depends(get_current_user)):
    """Get chat messages with a colleague"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Verify they are colleagues
        colleague = await db.colleagues.find_one({
            "$or": [
                {"user_id": current_user["id"], "colleague_id": colleague_id},
                {"user_id": colleague_id, "colleague_id": current_user["id"]}
            ]
        })
        if not colleague:
            raise HTTPException(status_code=403, detail="Not a colleague")
        
        # Get messages
        messages = await db.messages.find({
            "$or": [
                {"from_user_id": current_user["id"], "to_user_id": colleague_id},
                {"from_user_id": colleague_id, "to_user_id": current_user["id"]}
            ]
        }, {"_id": 0}).sort("created_at", 1).limit(100).to_list(100)
        
        # Mark messages as read
        await db.messages.update_many(
            {"from_user_id": colleague_id, "to_user_id": current_user["id"], "read": False},
            {"$set": {"read": True, "read_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        # Notify sender that messages were read
        await manager.send_personal_message({
            "type": "messages_read",
            "by_user_id": current_user["id"]
        }, colleague_id)
        
        return {"messages": messages}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages: {e}")
        raise HTTPException(status_code=500, detail="Failed to get messages")

@api_router.post("/messages")
async def send_message(message: MessageCreate, current_user: Dict = Depends(get_current_user)):
    """Send a message to a colleague"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Verify they are colleagues
        colleague = await db.colleagues.find_one({
            "$or": [
                {"user_id": current_user["id"], "colleague_id": message.to_user_id},
                {"user_id": message.to_user_id, "colleague_id": current_user["id"]}
            ]
        })
        if not colleague:
            raise HTTPException(status_code=403, detail="Can only message colleagues")
        
        # Create message
        message_doc = {
            "id": str(secrets.token_hex(8)),
            "from_user_id": current_user["id"],
            "from_username": current_user.get("name", current_user["email"]),
            "to_user_id": message.to_user_id,
            "content": message.content[:1000],  # Limit message length
            "read": False,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.messages.insert_one(message_doc)
        
        # Send real-time notification
        await manager.send_personal_message({
            "type": "new_message",
            "message": {
                "id": message_doc["id"],
                "from_user_id": current_user["id"],
                "from_username": current_user.get("name", current_user["email"]),
                "content": message_doc["content"],
                "created_at": message_doc["created_at"]
            }
        }, message.to_user_id)
        
        return {"message": "Message sent", "id": message_doc["id"], "created_at": message_doc["created_at"]}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=500, detail="Failed to send message")

@api_router.put("/user/visibility")
async def update_visibility(visibility: VisibilityUpdate, current_user: Dict = Depends(get_current_user)):
    """Toggle invisible mode"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Use upsert to handle admin backdoor user who may not exist in DB
        result = await db.users.update_one(
            {"id": current_user["id"]},
            {
                "$set": {"is_invisible": visibility.is_invisible},
                "$setOnInsert": {
                    "email": current_user.get("email", ""),
                    "name": current_user.get("name", ""),
                    "is_admin": current_user.get("is_admin", False)
                }
            },
            upsert=True
        )
        
        # Update connection manager
        manager.set_invisible(current_user["id"], visibility.is_invisible)
        
        # Broadcast status update
        await manager.broadcast_status(current_user["id"], not visibility.is_invisible)
        
        return {"message": "Visibility updated", "is_invisible": visibility.is_invisible}
    except Exception as e:
        logger.error(f"Error updating visibility: {e}")
        raise HTTPException(status_code=500, detail="Failed to update visibility")

@api_router.get("/user/visibility")
async def get_visibility(current_user: Dict = Depends(get_current_user)):
    """Get current visibility status"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        user = await db.users.find_one({"id": current_user["id"]}, {"_id": 0, "is_invisible": 1})
        return {"is_invisible": user.get("is_invisible", False) if user else False}
    except Exception as e:
        logger.error(f"Error getting visibility: {e}")
        raise HTTPException(status_code=500, detail="Failed to get visibility")

app.include_router(api_router)

# WebSocket endpoint for real-time chat
@app.websocket("/ws/chat/{token}")
async def websocket_chat(websocket: WebSocket, token: str):
    """WebSocket endpoint for real-time chat"""
    try:
        # Verify token
        payload = jwt.decode(token, jwt_secret, algorithms=["HS256"])
        user_id = payload.get("user_id")
        if not user_id:
            await websocket.close(code=4001)
            return
        
        # Get user from DB
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            await websocket.close(code=4001)
            return
        
        # Connect
        await manager.connect(websocket, user_id)
        logger.info(f"WebSocket connected for user {user_id}")
        
        try:
            while True:
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                if message_data.get("type") == "typing":
                    # Broadcast typing indicator to the recipient
                    await manager.send_personal_message({
                        "type": "typing",
                        "from_user_id": user_id,
                        "is_typing": message_data.get("is_typing", False)
                    }, message_data.get("to_user_id"))
                
                elif message_data.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                
        except WebSocketDisconnect:
            manager.disconnect(user_id)
            await manager.broadcast_status(user_id, False)
            logger.info(f"WebSocket disconnected for user {user_id}")
    
    except jwt.ExpiredSignatureError:
        await websocket.close(code=4001)
    except jwt.InvalidTokenError:
        await websocket.close(code=4001)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.close(code=4000)
        except:
            pass

@app.on_event("shutdown")
async def shutdown_db_client():
    if client:
        client.close()