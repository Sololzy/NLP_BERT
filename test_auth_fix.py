#!/usr/bin/env python
"""Test auth with better error handling"""
import requests
import json

# Register
print("Registering...")
data = {
    'username': 'testuser_unique123',
    'email': 'testunique123@example.com',
    'password': 'password123',
    'full_name': 'Test User',
    'role': 'student'
}
response = requests.post('http://localhost:8000/api/auth/register', json=data)
print(f"Register status: {response.status_code}")
result = response.json()
print(f"Response: {json.dumps(result, indent=2)}")

if response.status_code != 201:
    print("Registration failed, exiting...")
    exit(1)

token = result.get('access_token')
print(f"\nGot token: {token[:20]}...")

# Test with auth
print("\nTesting /api/qa/contexts with Bearer token...")
headers = {'Authorization': f'Bearer {token}'}
response = requests.get('http://localhost:8000/api/qa/contexts', headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

# Test /me endpoint
print("\nTesting /api/auth/me...")
response = requests.get('http://localhost:8000/api/auth/me', headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
