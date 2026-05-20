#!/usr/bin/env python
"""Debug API authentication"""
import requests
import json

# Register
print("Registering...")
data = {
    'username': 'debuguser',
    'email': 'debug@example.com',
    'password': 'password123',
    'full_name': 'Debug User',
    'role': 'student'
}
response = requests.post('http://localhost:8000/api/auth/register', json=data)
result = response.json()
print(f"Register status: {response.status_code}")
token = result.get('access_token')
print(f"Got token: {token[:20]}...")

# Test with different auth header formats
print("\n" + "="*60)
print("Testing different auth header formats")
print("="*60)

# Format 1: Bearer token (standard)
print("\n1. Authorization: Bearer {token}")
headers = {'Authorization': f'Bearer {token}'}
response = requests.get('http://localhost:8000/api/qa/contexts', headers=headers)
print(f"Status: {response.status_code}")
if response.status_code != 200:
    print(f"Error: {response.json()}")
else:
    print(f"Success: {len(response.json())} contexts found")

# Format 2: Just token
print("\n2. Authorization: {token}")
headers = {'Authorization': token}
response = requests.get('http://localhost:8000/api/qa/contexts', headers=headers)
print(f"Status: {response.status_code}")
if response.status_code != 200:
    print(f"Error: {response.json()}")
else:
    print(f"Success: {len(response.json())} contexts found")

# Check if /me endpoint works
print("\n3. Testing /me endpoint (get current user)")
headers = {'Authorization': f'Bearer {token}'}
response = requests.get('http://localhost:8000/api/auth/me', headers=headers)
print(f"Status: {response.status_code}")
if response.status_code != 200:
    print(f"Error: {response.json()}")
else:
    print(f"Success: {response.json()}")
