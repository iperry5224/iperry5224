#!/usr/bin/env python3
"""
Detailed API testing for 0ption23 Congressional Trading Intelligence
Testing LIVE QuiverQuant data integration
"""

import requests
import json
from datetime import datetime

class DetailedAPITester:
    def __init__(self, base_url="https://congressional-trade.preview.emergentagent.com"):
        self.base_url = base_url
        self.results = []
        
    def test_endpoint(self, name, endpoint, params=None, expected_fields=None):
        """Test a specific endpoint with detailed validation"""
        url = f"{self.base_url}/api/{endpoint}"
        
        print(f"\n🔍 Testing: {name}")
        print(f"   URL: {url}")
        if params:
            print(f"   Params: {params}")
        
        try:
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                
                # Validate expected fields
                if expected_fields:
                    missing = [field for field in expected_fields if field not in data]
                    if missing:
                        print(f"⚠️  Missing fields: {missing}")
                        self.results.append({"test": name, "status": "partial", "issue": f"Missing fields: {missing}"})
                    else:
                        print(f"✅ All expected fields present: {expected_fields}")
                        self.results.append({"test": name, "status": "pass"})
                else:
                    self.results.append({"test": name, "status": "pass"})
                
                return True, data
            else:
                print(f"❌ Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                self.results.append({"test": name, "status": "fail", "error": f"Status {response.status_code}"})
                return False, {}
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.results.append({"test": name, "status": "fail", "error": str(e)})
            return False, {}
    
    def validate_live_data(self, data, data_type):
        """Validate that data appears to be live/real"""
        print(f"\n📊 Validating {data_type} data quality:")
        
        if data_type == "trades":
            trades = data.get('trades', [])
            if not trades:
                print("⚠️  No trades found")
                return False
                
            print(f"   Found {len(trades)} trades")
            
            # Check for real politician names
            real_politicians = ['Gilbert Cisneros', 'Cleo Fields', 'Tim Moore', 'Nancy Pelosi']
            found_real = [t['politician_name'] for t in trades[:10] if any(real in t['politician_name'] for real in real_politicians)]
            if found_real:
                print(f"✅ Found real politicians: {found_real[:3]}")
            else:
                print("⚠️  No recognized real politicians in first 10 trades")
            
            # Check for real stock tickers
            real_tickers = ['GOOGL', 'MSFT', 'AAPL', 'NVDA', 'TSLA', 'CBRL']
            found_tickers = [t['ticker'] for t in trades[:10] if t['ticker'] in real_tickers]
            if found_tickers:
                print(f"✅ Found real stock tickers: {found_tickers[:3]}")
            else:
                print("⚠️  No major stock tickers in first 10 trades")
            
            # Check source field
            quiver_sources = [t for t in trades[:5] if t.get('source') == 'quiverquant']
            if quiver_sources:
                print(f"✅ Data sourced from QuiverQuant: {len(quiver_sources)}/5 trades")
            else:
                print("⚠️  No QuiverQuant source attribution found")
            
            # Check recent dates
            recent_dates = [t for t in trades[:5] if '2025' in str(t.get('transaction_date', ''))]
            if recent_dates:
                print(f"✅ Recent transaction dates found: {len(recent_dates)}/5 trades")
            else:
                print("⚠️  No recent (2025) transaction dates found")
                
            return len(trades) > 0
            
        elif data_type == "statistics":
            total = data.get('total_trades', 0)
            buys = data.get('buy_count', 0)
            sells = data.get('sell_count', 0)
            
            print(f"   Total trades: {total}")
            print(f"   Buy count: {buys}")
            print(f"   Sell count: {sells}")
            
            if total > 0 and buys > 0 and sells > 0:
                print("✅ All counts are positive (live data)")
                return True
            else:
                print("⚠️  Some counts are zero")
                return False
                
        elif data_type == "stocks":
            stocks = data.get('stocks', [])
            if not stocks:
                print("⚠️  No stocks found")
                return False
                
            print(f"   Found {len(stocks)} trending stocks")
            
            # Check for major tickers
            major_tickers = [s['ticker'] for s in stocks[:5] if s['ticker'] in ['GOOGL', 'MSFT', 'AAPL', 'NVDA', 'TSLA']]
            if major_tickers:
                print(f"✅ Found major stock tickers: {major_tickers}")
            else:
                print("⚠️  No major stock tickers in top 5")
                
            return len(stocks) > 0
            
        elif data_type == "politicians":
            politicians = data.get('politicians', [])
            if not politicians:
                print("⚠️  No politicians found")
                return False
                
            print(f"   Found {len(politicians)} politicians")
            
            # Check for real names
            real_names = [p['name'] for p in politicians[:5] if any(real in p['name'] for real in ['Gilbert', 'Cleo', 'Tim', 'Nancy'])]
            if real_names:
                print(f"✅ Found real politician names: {real_names}")
            else:
                print("⚠️  No recognized real politicians in top 5")
                
            return len(politicians) > 0
        
        return True

def main():
    print("🚀 Detailed API Testing - 0ption23 Congressional Trading Intelligence")
    print("Testing LIVE QuiverQuant data integration")
    print("=" * 70)
    
    tester = DetailedAPITester()
    
    # Test 1: GET /api/trades?limit=10
    print("\n" + "="*50)
    print("TEST 1: GET /api/trades?limit=10")
    print("="*50)
    success, data = tester.test_endpoint(
        "Trades with limit", 
        "trades", 
        params={'limit': 10},
        expected_fields=['trades', 'count']
    )
    if success:
        tester.validate_live_data(data, "trades")
    
    # Test 2: GET /api/statistics
    print("\n" + "="*50)
    print("TEST 2: GET /api/statistics")
    print("="*50)
    success, data = tester.test_endpoint(
        "Statistics", 
        "statistics",
        expected_fields=['total_trades', 'buy_count', 'sell_count', 'most_active_politician']
    )
    if success:
        tester.validate_live_data(data, "statistics")
    
    # Test 3: GET /api/stocks/trending
    print("\n" + "="*50)
    print("TEST 3: GET /api/stocks/trending")
    print("="*50)
    success, data = tester.test_endpoint(
        "Trending stocks", 
        "stocks/trending",
        expected_fields=['stocks', 'count']
    )
    if success:
        tester.validate_live_data(data, "stocks")
    
    # Test 4: GET /api/politicians?limit=5
    print("\n" + "="*50)
    print("TEST 4: GET /api/politicians?limit=5")
    print("="*50)
    success, data = tester.test_endpoint(
        "Politicians with limit", 
        "politicians", 
        params={'limit': 5},
        expected_fields=['politicians', 'count']
    )
    if success:
        tester.validate_live_data(data, "politicians")
    
    # Test 5: GET /api/trades?politician=Cleo
    print("\n" + "="*50)
    print("TEST 5: GET /api/trades?politician=Cleo")
    print("="*50)
    success, data = tester.test_endpoint(
        "Filter by politician Cleo", 
        "trades", 
        params={'politician': 'Cleo'},
        expected_fields=['trades', 'count']
    )
    if success:
        trades = data.get('trades', [])
        if trades:
            print(f"✅ Found {len(trades)} trades for politicians with 'Cleo' in name")
            for trade in trades[:3]:
                print(f"   - {trade['politician_name']}: {trade['ticker']} ({trade['transaction_type']})")
        else:
            print("⚠️  No trades found for 'Cleo'")
    
    # Test 6: GET /api/trades?ticker=GOOGL
    print("\n" + "="*50)
    print("TEST 6: GET /api/trades?ticker=GOOGL")
    print("="*50)
    success, data = tester.test_endpoint(
        "Filter by ticker GOOGL", 
        "trades", 
        params={'ticker': 'GOOGL'},
        expected_fields=['trades', 'count']
    )
    if success:
        trades = data.get('trades', [])
        if trades:
            print(f"✅ Found {len(trades)} GOOGL trades")
            for trade in trades[:3]:
                print(f"   - {trade['politician_name']}: {trade['transaction_type']} on {trade['transaction_date']}")
        else:
            print("⚠️  No GOOGL trades found")
    
    # Test 7: GET /api/health
    print("\n" + "="*50)
    print("TEST 7: GET /api/health")
    print("="*50)
    tester.test_endpoint(
        "Health check", 
        "health",
        expected_fields=['status', 'database']
    )
    
    # Summary
    print("\n" + "="*70)
    print("📊 DETAILED TEST SUMMARY")
    print("="*70)
    
    passed = len([r for r in tester.results if r['status'] == 'pass'])
    partial = len([r for r in tester.results if r['status'] == 'partial'])
    failed = len([r for r in tester.results if r['status'] == 'fail'])
    
    print(f"✅ Passed: {passed}")
    print(f"⚠️  Partial: {partial}")
    print(f"❌ Failed: {failed}")
    print(f"📈 Success Rate: {(passed/(passed+partial+failed))*100:.1f}%")
    
    if failed > 0:
        print(f"\n❌ FAILED TESTS:")
        for result in tester.results:
            if result['status'] == 'fail':
                print(f"   - {result['test']}: {result.get('error', 'Unknown error')}")
    
    if partial > 0:
        print(f"\n⚠️  PARTIAL TESTS:")
        for result in tester.results:
            if result['status'] == 'partial':
                print(f"   - {result['test']}: {result.get('issue', 'Unknown issue')}")
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit(main())