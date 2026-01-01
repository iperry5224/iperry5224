import requests
import sys
import json
from datetime import datetime

class CongressionalTradingAPITester:
    def __init__(self, base_url="https://tradeintel-gov.preview.emergentagent.com"):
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

    def test_error_handling(self):
        """Test error handling"""
        print("\n=== TESTING ERROR HANDLING ===")
        
        # Test non-existent politician
        self.run_test("Non-existent Politician", "GET", "api/politician/NonExistentPolitician123", 404)
        
        # Test non-existent stock (should return empty data or 404)
        success, data = self.run_test("Non-existent Stock", "GET", "api/stocks/NONEXISTENT", 200)
        if not success:
            # Try 404 as alternative
            self.run_test("Non-existent Stock (404)", "GET", "api/stocks/NONEXISTENT", 404)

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