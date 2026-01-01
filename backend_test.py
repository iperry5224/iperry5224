import requests
import sys
import json
from datetime import datetime

class CongressionalTradingAPITester:
    def __init__(self, base_url="https://congressional-trade.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.admin_token = None
        self.user_token = None

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        default_headers = {'Content-Type': 'application/json'}
        if headers:
            default_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=default_headers, params=params, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=default_headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict):
                        print(f"   Response keys: {list(response_data.keys())}")
                    return True, response_data
                except:
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    'name': name,
                    'endpoint': endpoint,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'response': response.text[:200]
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                'name': name,
                'endpoint': endpoint,
                'error': str(e)
            })
            return False, {}

    def test_health_endpoints(self):
        """Test basic health endpoints"""
        print("\n=== TESTING HEALTH ENDPOINTS ===")
        
        # Test root endpoint
        self.run_test("Root API", "GET", "api/", 200)
        
        # Test health check
        self.run_test("Health Check", "GET", "api/health", 200)

    def test_statistics_endpoint(self):
        """Test statistics endpoint"""
        print("\n=== TESTING STATISTICS ENDPOINT ===")
        
        success, data = self.run_test("Dashboard Statistics", "GET", "api/statistics", 200)
        
        if success and isinstance(data, dict):
            required_fields = ['total_trades', 'recent_trades_24h', 'buy_count', 'sell_count']
            missing_fields = [field for field in required_fields if field not in data]
            if missing_fields:
                print(f"⚠️  Missing required fields: {missing_fields}")
            else:
                print(f"✅ All required statistics fields present")
                print(f"   Total trades: {data.get('total_trades', 0)}")
                print(f"   24h activity: {data.get('recent_trades_24h', 0)}")
                print(f"   Buys: {data.get('buy_count', 0)}")
                print(f"   Sells: {data.get('sell_count', 0)}")

    def test_trades_endpoints(self):
        """Test trades endpoints"""
        print("\n=== TESTING TRADES ENDPOINTS ===")
        
        # Test get all trades
        success, data = self.run_test("Get All Trades", "GET", "api/trades", 200)
        
        if success and isinstance(data, dict):
            trades = data.get('trades', [])
            print(f"   Found {len(trades)} trades")
            
            if trades:
                # Test trade structure
                first_trade = trades[0]
                required_fields = ['politician_name', 'ticker', 'transaction_type', 'transaction_date']
                missing_fields = [field for field in required_fields if field not in first_trade]
                if missing_fields:
                    print(f"⚠️  Trade missing required fields: {missing_fields}")
                else:
                    print(f"✅ Trade structure valid")
        
        # Test trades with filters
        self.run_test("Filter by Ticker", "GET", "api/trades", 200, params={'ticker': 'NVDA'})
        self.run_test("Filter by Politician", "GET", "api/trades", 200, params={'politician': 'Pelosi'})
        self.run_test("Filter by Transaction Type", "GET", "api/trades", 200, params={'transaction_type': 'buy'})
        self.run_test("Filter with Limit", "GET", "api/trades", 200, params={'limit': 10})

    def test_politicians_endpoints(self):
        """Test politicians endpoints"""
        print("\n=== TESTING POLITICIANS ENDPOINTS ===")
        
        # Test get politicians
        success, data = self.run_test("Get Politicians", "GET", "api/politicians", 200)
        
        if success and isinstance(data, dict):
            politicians = data.get('politicians', [])
            print(f"   Found {len(politicians)} politicians")
            
            if politicians:
                # Test politician structure
                first_politician = politicians[0]
                required_fields = ['name', 'party', 'total_trades']
                missing_fields = [field for field in required_fields if field not in first_politician]
                if missing_fields:
                    print(f"⚠️  Politician missing required fields: {missing_fields}")
                else:
                    print(f"✅ Politician structure valid")
                    
                # Test politician detail endpoint
                politician_name = first_politician['name']
                self.run_test(f"Get Politician Detail: {politician_name}", "GET", f"api/politician/{politician_name}", 200)

    def test_stocks_endpoints(self):
        """Test stocks endpoints"""
        print("\n=== TESTING STOCKS ENDPOINTS ===")
        
        # Test trending stocks
        success, data = self.run_test("Get Trending Stocks", "GET", "api/stocks/trending", 200)
        
        if success and isinstance(data, dict):
            stocks = data.get('stocks', [])
            print(f"   Found {len(stocks)} trending stocks")
            
            if stocks:
                # Test stock structure
                first_stock = stocks[0]
                required_fields = ['ticker', 'total_trades']
                missing_fields = [field for field in required_fields if field not in first_stock]
                if missing_fields:
                    print(f"⚠️  Stock missing required fields: {missing_fields}")
                else:
                    print(f"✅ Stock structure valid")
                    
                # Test stock detail endpoint
                ticker = first_stock['ticker']
                self.run_test(f"Get Stock Detail: {ticker}", "GET", f"api/stocks/{ticker}", 200)

    def test_authentication_endpoints(self):
        """Test authentication endpoints"""
        print("\n=== TESTING AUTHENTICATION ENDPOINTS ===")
        
        # Test user registration with unique email
        import time
        unique_email = f"testuser{int(time.time())}@test.com"
        register_data = {
            "email": unique_email,
            "password": "password123",
            "name": "Test User"
        }
        success, data = self.run_test("User Registration", "POST", "api/auth/register", 200, data=register_data)
        
        if success and isinstance(data, dict):
            if 'token' in data and 'user' in data:
                user = data['user']
                if user.get('subscription_status') == 'inactive':
                    print(f"✅ Registration successful - User created with inactive subscription")
                    print(f"   User ID: {user.get('id')}")
                    print(f"   Email: {user.get('email')}")
                    print(f"   Subscription: {user.get('subscription_status')}")
                    self.user_token = data['token']
                else:
                    print(f"⚠️  User created but subscription status is: {user.get('subscription_status')}")
            else:
                print(f"⚠️  Registration response missing token or user data")
        
        # Test regular user login
        login_data = {
            "email": "test@example.com",
            "password": "test123"
        }
        success, data = self.run_test("Regular User Login", "POST", "api/auth/login", 200, data=login_data)
        
        if success and isinstance(data, dict):
            if 'token' in data and 'user' in data:
                print(f"✅ Regular login successful")
                print(f"   User: {data['user'].get('email')}")
                print(f"   Subscription: {data['user'].get('subscription_status')}")
                # Store regular user token for subscription testing
                if not self.user_token:
                    self.user_token = data['token']
            else:
                print(f"⚠️  Login response missing token or user data")
        
        # Test admin backdoor login
        admin_login_data = {
            "email": "celebration23",
            "password": "k33pwinning2026"
        }
        success, data = self.run_test("Admin Backdoor Login", "POST", "api/auth/login", 200, data=admin_login_data)
        
        if success and isinstance(data, dict):
            if 'token' in data and 'user' in data:
                user = data['user']
                if user.get('is_admin') and user.get('subscription_status') == 'active':
                    print(f"✅ Admin backdoor successful - Full access granted")
                    print(f"   Admin status: {user.get('is_admin')}")
                    print(f"   Subscription: {user.get('subscription_status')}")
                    self.admin_token = data['token']
                else:
                    print(f"⚠️  Admin login but missing admin privileges or active subscription")
                    print(f"   Admin: {user.get('is_admin')}, Subscription: {user.get('subscription_status')}")
            else:
                print(f"⚠️  Admin login response missing token or user data")

    def test_new_authentication_features(self):
        """Test new authentication features: email verification, password reset, subscription cancel"""
        print("\n=== TESTING NEW AUTHENTICATION FEATURES ===")
        
        # Store tokens for testing
        verification_token = None
        reset_token = None
        new_user_token = None
        
        # 1. Test user registration with email verification
        import time
        unique_email = f"newtest{int(time.time())}@example.com"
        register_data = {
            "email": unique_email,
            "password": "password123",
            "name": "New Test User"
        }
        
        success, data = self.run_test("Register with Email Verification", "POST", "api/auth/register", 200, data=register_data)
        
        if success and isinstance(data, dict):
            user = data.get('user', {})
            if user.get('email_verified') == False and 'verification_token' in data:
                print(f"✅ Registration successful with email verification required")
                print(f"   Email verified: {user.get('email_verified')}")
                print(f"   Verification token provided: {'verification_token' in data}")
                verification_token = data.get('verification_token')
                new_user_token = data.get('token')
            else:
                print(f"⚠️  Registration response missing verification requirements")
                print(f"   Email verified: {user.get('email_verified')}")
                print(f"   Has verification token: {'verification_token' in data}")
        
        # 2. Test email verification
        if verification_token:
            success, data = self.run_test("Verify Email", "POST", f"api/auth/verify-email?token={verification_token}", 200)
            
            if success and isinstance(data, dict):
                if data.get('message') == 'Email verified successfully':
                    print(f"✅ Email verification successful")
                else:
                    print(f"⚠️  Unexpected verification response: {data}")
        else:
            print("⚠️  No verification token available for testing")
        
        # 3. Test forgot password
        forgot_password_data = {
            "email": "test@example.com"
        }
        
        success, data = self.run_test("Forgot Password", "POST", "api/auth/forgot-password", 200, data=forgot_password_data)
        
        if success and isinstance(data, dict):
            if 'reset_token' in data:
                print(f"✅ Password reset request successful (mock mode)")
                print(f"   Reset token provided: {'reset_token' in data}")
                reset_token = data.get('reset_token')
            else:
                print(f"✅ Password reset request successful")
                print(f"   Message: {data.get('message', 'No message')}")
        
        # 4. Test password reset
        if reset_token:
            reset_password_data = {
                "token": reset_token,
                "new_password": "newpassword123"
            }
            
            success, data = self.run_test("Reset Password", "POST", "api/auth/reset-password", 200, data=reset_password_data)
            
            if success and isinstance(data, dict):
                if data.get('message') == 'Password reset successfully':
                    print(f"✅ Password reset successful")
                else:
                    print(f"⚠️  Unexpected reset response: {data}")
        else:
            print("⚠️  No reset token available for testing")
        
        # 5. Test resend verification email (requires authenticated user)
        if new_user_token:
            auth_headers = {'Authorization': f'Bearer {new_user_token}'}
            success, data = self.run_test("Resend Verification Email", "POST", "api/auth/resend-verification", 200, headers=auth_headers)
            
            if success and isinstance(data, dict):
                if 'verification_token' in data:
                    print(f"✅ Resend verification successful (mock mode)")
                    print(f"   New verification token provided: {'verification_token' in data}")
                else:
                    print(f"✅ Resend verification successful")
                    print(f"   Message: {data.get('message', 'No message')}")
        else:
            print("⚠️  No user token available for resend verification testing")

    def test_subscription_cancel(self):
        """Test subscription cancellation"""
        print("\n=== TESTING SUBSCRIPTION CANCELLATION ===")
        
        # First, create a user with active subscription for testing
        # We'll use the admin token since admin has active subscription
        if self.admin_token:
            auth_headers = {'Authorization': f'Bearer {self.admin_token}'}
            
            # Test subscription cancel (should fail for admin)
            success, data = self.run_test("Cancel Subscription (Admin - Should Fail)", "POST", "api/subscription/cancel", 400, headers=auth_headers)
            
            if success and isinstance(data, dict):
                if 'Admin accounts cannot be cancelled' in data.get('detail', ''):
                    print(f"✅ Admin subscription cancel correctly rejected")
                else:
                    print(f"⚠️  Unexpected admin cancel response: {data}")
        
        # Test cancel without authentication
        success, data = self.run_test("Cancel Subscription (No Auth)", "POST", "api/subscription/cancel", 401)
        
        if success:
            print(f"✅ Subscription cancel correctly requires authentication")

    def test_authentication_flow(self):
        """Test complete authentication flow: register → verify → forgot → reset"""
        print("\n=== TESTING COMPLETE AUTHENTICATION FLOW ===")
        
        import time
        flow_email = f"flowtest{int(time.time())}@example.com"
        
        # Step 1: Register
        register_data = {
            "email": flow_email,
            "password": "originalpass123",
            "name": "Flow Test User"
        }
        
        success, data = self.run_test("Flow Step 1: Register", "POST", "api/auth/register", 200, data=register_data)
        
        verification_token = None
        if success and isinstance(data, dict):
            verification_token = data.get('verification_token')
            print(f"   Registration complete, verification token: {verification_token is not None}")
        
        # Step 2: Verify email
        if verification_token:
            success, data = self.run_test("Flow Step 2: Verify Email", "POST", f"api/auth/verify-email?token={verification_token}", 200)
            
            if success:
                print(f"   Email verification complete")
        
        # Step 3: Forgot password
        forgot_data = {"email": flow_email}
        success, data = self.run_test("Flow Step 3: Forgot Password", "POST", "api/auth/forgot-password", 200, data=forgot_data)
        
        reset_token = None
        if success and isinstance(data, dict):
            reset_token = data.get('reset_token')
            print(f"   Password reset request complete, reset token: {reset_token is not None}")
        
        # Step 4: Reset password
        if reset_token:
            reset_data = {
                "token": reset_token,
                "new_password": "newflowpass123"
            }
            success, data = self.run_test("Flow Step 4: Reset Password", "POST", "api/auth/reset-password", 200, data=reset_data)
            
            if success:
                print(f"   Password reset complete")
        
        # Step 5: Login with new password
        login_data = {
            "email": flow_email,
            "password": "newflowpass123"
        }
        success, data = self.run_test("Flow Step 5: Login with New Password", "POST", "api/auth/login", 200, data=login_data)
        
        if success and isinstance(data, dict):
            if 'token' in data:
                print(f"✅ Complete authentication flow successful")
                print(f"   User can login with new password")
            else:
                print(f"⚠️  Login successful but no token returned")
        
        print(f"✅ Authentication flow testing complete")

    def test_authenticated_endpoints(self):
        """Test endpoints that require authentication"""
        print("\n=== TESTING AUTHENTICATED ENDPOINTS ===")
        
        if not self.admin_token:
            print("⚠️  No admin token available, skipping authenticated tests")
            return
        
        # Test /api/auth/me with admin token
        auth_headers = {'Authorization': f'Bearer {self.admin_token}'}
        success, data = self.run_test("Get User Info (Admin)", "GET", "api/auth/me", 200, headers=auth_headers)
        
        if success and isinstance(data, dict):
            if data.get('is_admin') and data.get('subscription_status') == 'active':
                print(f"✅ Admin user info retrieved successfully")
                print(f"   Email: {data.get('email')}")
                print(f"   Admin: {data.get('is_admin')}")
                print(f"   Subscription: {data.get('subscription_status')}")
            else:
                print(f"⚠️  User info missing admin privileges or active subscription")

    def test_subscription_endpoints(self):
        """Test subscription endpoints"""
        print("\n=== TESTING SUBSCRIPTION ENDPOINTS ===")
        
        # Test subscription checkout with regular user token (not admin)
        if self.user_token:
            auth_headers = {'Authorization': f'Bearer {self.user_token}'}
            success, data = self.run_test("Create Checkout Session (Regular User)", "POST", "api/subscription/checkout", 200, headers=auth_headers)
            
            if success and isinstance(data, dict):
                if 'checkout_url' in data and 'session_id' in data:
                    print(f"✅ Checkout session created successfully")
                    print(f"   Session ID: {data.get('session_id')}")
                    print(f"   Checkout URL present: {'checkout_url' in data}")
                else:
                    print(f"⚠️  Checkout response missing required fields")
                    print(f"   Available keys: {list(data.keys())}")
        else:
            print("⚠️  No user token available for subscription testing")
        
        # Test admin checkout (should fail - already subscribed)
        if self.admin_token:
            auth_headers = {'Authorization': f'Bearer {self.admin_token}'}
            success, data = self.run_test("Create Checkout Session (Admin - Should Fail)", "POST", "api/subscription/checkout", 400, headers=auth_headers)
            
            if success and isinstance(data, dict):
                if 'detail' in data and 'Already subscribed' in data['detail']:
                    print(f"✅ Admin checkout correctly rejected - Already subscribed")
                else:
                    print(f"⚠️  Unexpected admin checkout response: {data}")
        
        # Test subscription checkout without token (should fail)
        success, data = self.run_test("Checkout Without Auth", "POST", "api/subscription/checkout", 401)
    def test_error_handling(self):
        """Test error handling"""
        print("\n=== TESTING ERROR HANDLING ===")
        
        # Test non-existent politician
        self.run_test("Non-existent Politician", "GET", "api/politician/NonExistentPolitician123", 404)
        
        # Test non-existent stock (should return 404)
        self.run_test("Non-existent Stock", "GET", "api/stocks/NONEXISTENT", 404)

    def test_trades_endpoint_verification(self):
        """Verify trades endpoint still works (as requested in review)"""
        print("\n=== VERIFYING TRADES ENDPOINT ===")
        
        success, data = self.run_test("Verify Trades Endpoint", "GET", "api/trades", 200)
        
        if success and isinstance(data, dict):
            trades = data.get('trades', [])
            print(f"✅ Trades endpoint working - Found {len(trades)} trades")
            if trades:
                print(f"   Sample trade: {trades[0].get('politician_name')} - {trades[0].get('ticker')}")
        else:
            print(f"❌ Trades endpoint not working properly")

    def print_summary(self):
        """Print test summary"""
        print(f"\n{'='*50}")
        print(f"📊 TEST SUMMARY")
        print(f"{'='*50}")
        print(f"Tests run: {self.tests_run}")
        print(f"Tests passed: {self.tests_passed}")
        print(f"Tests failed: {self.tests_run - self.tests_passed}")
        print(f"Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ FAILED TESTS:")
            for test in self.failed_tests:
                error_msg = test.get('error', f"Expected {test.get('expected')}, got {test.get('actual')}")
                print(f"   - {test['name']}: {error_msg}")
        
        return self.tests_passed == self.tests_run

def main():
    print("🚀 Starting Congressional Trading API Tests")
    print("=" * 50)
    
    tester = CongressionalTradingAPITester()
    
    # Run all test suites
    tester.test_health_endpoints()
    tester.test_authentication_endpoints()
    tester.test_new_authentication_features()
    tester.test_subscription_cancel()
    tester.test_authentication_flow()
    tester.test_authenticated_endpoints()
    tester.test_subscription_endpoints()
    tester.test_trades_endpoint_verification()
    tester.test_statistics_endpoint()
    tester.test_trades_endpoints()
    tester.test_politicians_endpoints()
    tester.test_stocks_endpoints()
    tester.test_error_handling()
    
    # Print summary
    all_passed = tester.print_summary()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())