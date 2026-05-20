#!/usr/bin/env python
"""Decode JWT token manually"""
from jose import jwt, JWTError
import requests
import json
from datetime import datetime

# Configuration
SECRET_KEY = "smart-academic-assistant-secret-key-change-in-production"
ALGORITHM = "HS256"

# Register
print("Registering...")
data = {
    'username': 'jwtdebuguser',
    'email': 'jwtdebug@example.com',
    'password': 'password123',
    'full_name': 'JWT Debug',
    'role': 'student'
}
response = requests.post('http://localhost:8000/api/auth/register', json=data)
result = response.json()
token = result.get('access_token')

print(f"\nToken: {token}")
print(f"Token length: {len(token)}")

# Try to decode it
print("\n" + "="*60)
print("Decoding JWT Token")
print("="*60)

try:
    # Decode with verification
    print("\n1. Decoding with verification...")
    decoded_with_verify = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print(json.dumps(decoded_with_verify, indent=2))
    print("✓ Token verification successful!")
    
except JWTError as e:
    print(f"✗ JWTError: {e}")
except Exception as e:
    print(f"✗ Other error: {type(e).__name__}: {e}")

# Check token expiration
print("\n" + "="*60)
print("Token Expiration Info")
print("="*60)
try:
    decoded = jwt.decode(token, options={"verify_signature": False})
    if 'exp' in decoded:
        exp_timestamp = decoded['exp']
        exp_datetime = datetime.utcfromtimestamp(exp_timestamp)
        print(f"Expires at: {exp_datetime}")
        print(f"Seconds until expiration: {exp_timestamp - datetime.utcnow().timestamp():.0f}")
except Exception as e:
    print(f"Error: {e}")
