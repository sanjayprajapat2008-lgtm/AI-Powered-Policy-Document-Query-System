#!/usr/bin/env python3
"""
Simple test script to validate Abhaya application functionality
"""

import requests
import json
import sys
import time

def test_server_connection(base_url="http://localhost:5000"):
    """Test if the server is running and responding"""
    try:
        response = requests.get(base_url, timeout=5)
        if response.status_code == 200:
            print("✅ Server is running and responding")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error connecting to server: {e}")
        return False

def test_login_credentials(base_url="http://localhost:5000"):
    """Test the admin login credentials"""
    try:
        login_data = {
            'username': 'vikas.24',
            'password': '123'
        }
        
        response = requests.post(f"{base_url}/login", data=login_data, allow_redirects=False, timeout=5)
        
        if response.status_code == 302:  # Redirect indicates successful login
            print("✅ Admin login credentials work correctly")
            return True
        else:
            print(f"❌ Admin login failed. Status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing login: {e}")
        return False

def test_api_endpoints(base_url="http://localhost:5000"):
    """Test API endpoints"""
    endpoints = [
        '/health-check',
        '/api/safety-reports',
        '/api/safe-routes'
    ]
    
    results = []
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"✅ {endpoint} - Working")
                results.append(True)
            else:
                print(f"⚠️  {endpoint} - Status: {response.status_code}")
                results.append(False)
        except Exception as e:
            print(f"❌ {endpoint} - Error: {e}")
            results.append(False)
    
    return all(results)

def test_sos_functionality(base_url="http://localhost:5000"):
    """Test SOS alert functionality (without actually sending)"""
    try:
        # This would normally require authentication, so we just test the endpoint exists
        response = requests.post(f"{base_url}/sos-alert", 
                               json={'latitude': 26.9124, 'longitude': 75.7873, 'timestamp': '2024-01-15T10:30:00Z'},
                               timeout=5)
        
        # We expect 401 (unauthorized) since we're not logged in
        if response.status_code == 401:
            print("✅ SOS endpoint exists and requires authentication")
            return True
        else:
            print(f"⚠️  SOS endpoint returned status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing SOS endpoint: {e}")
        return False

def main():
    print("🧪 Abhaya Application Test Suite")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    # Test server connection
    if not test_server_connection(base_url):
        print("\n❌ Server is not running. Please start the server first:")
        print("   python start_server.py")
        print("   or")
        print("   python app.py")
        sys.exit(1)
    
    print()
    
    # Test login credentials
    test_login_credentials(base_url)
    print()
    
    # Test API endpoints
    test_api_endpoints(base_url)
    print()
    
    # Test SOS functionality
    test_sos_functionality(base_url)
    print()
    
    print("🎉 Basic functionality tests completed!")
    print("\n📱 To test from your phone:")
    print("   1. Make sure your phone is on the same WiFi network")
    print("   2. Find your PC's IP address (shown when starting the server)")
    print("   3. Open http://[YOUR_PC_IP]:5000 in your phone's browser")
    print("   4. Login with vikas.24 / 123")
    print("   5. Test the SOS button and safety reporting features")

if __name__ == "__main__":
    main()
