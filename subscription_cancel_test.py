#!/usr/bin/env python3
"""
Focused test for subscription cancellation functionality
"""
import requests
import json

BASE_URL = "https://congressional-trade.preview.emergentagent.com"

def test_subscription_cancel():
    """Test subscription cancellation with different user types"""
    print("🔍 Testing Subscription Cancellation Functionality")
    print("=" * 50)
    
    # Test 1: Create a regular user and try to cancel (should fail - no active subscription)
    print("\n1. Testing cancel with inactive subscription user...")
    
    # Register a new user
    register_data = {
        "email": f"canceltest{int(__import__('time').time())}@example.com",
        "password": "password123",
        "name": "Cancel Test User"
    }
    
    response = requests.post(f"{BASE_URL}/api/auth/register", json=register_data)
    if response.status_code == 200:
        user_token = response.json().get('token')
        print(f"✅ User registered successfully")
        
        # Try to cancel subscription (should fail - no active subscription)
        headers = {'Authorization': f'Bearer {user_token}'}
        cancel_response = requests.post(f"{BASE_URL}/api/subscription/cancel", headers=headers)
        
        if cancel_response.status_code == 400:
            error_detail = cancel_response.json().get('detail', '')
            if 'No active subscription to cancel' in error_detail:
                print(f"✅ Correctly rejected - No active subscription")
            else:
                print(f"⚠️  Unexpected error: {error_detail}")
        else:
            print(f"❌ Unexpected status: {cancel_response.status_code}")
    
    # Test 2: Test with admin (should fail - admin accounts cannot be cancelled)
    print("\n2. Testing cancel with admin account...")
    
    admin_login = {
        "email": "celebration23",
        "password": "k33pwinning2026"
    }
    
    response = requests.post(f"{BASE_URL}/api/auth/login", json=admin_login)
    if response.status_code == 200:
        admin_token = response.json().get('token')
        print(f"✅ Admin login successful")
        
        # Try to cancel admin subscription (should fail)
        headers = {'Authorization': f'Bearer {admin_token}'}
        cancel_response = requests.post(f"{BASE_URL}/api/subscription/cancel", headers=headers)
        
        if cancel_response.status_code == 400:
            error_detail = cancel_response.json().get('detail', '')
            if 'Admin accounts cannot be cancelled' in error_detail:
                print(f"✅ Correctly rejected - Admin accounts cannot be cancelled")
            else:
                print(f"⚠️  Unexpected error: {error_detail}")
        else:
            print(f"❌ Unexpected status: {cancel_response.status_code}")
    
    # Test 3: Test without authentication
    print("\n3. Testing cancel without authentication...")
    
    cancel_response = requests.post(f"{BASE_URL}/api/subscription/cancel")
    if cancel_response.status_code == 401:
        print(f"✅ Correctly rejected - Authentication required")
    else:
        print(f"❌ Unexpected status: {cancel_response.status_code}")
    
    print("\n✅ Subscription cancellation tests completed")

if __name__ == "__main__":
    test_subscription_cancel()