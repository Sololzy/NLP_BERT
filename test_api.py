#!/usr/bin/env python
"""Quick API test script"""
import requests
import json

def test_api():
    # Test 1: Register
    print("=" * 50)
    print("Test 1: Registration")
    print("=" * 50)
    data = {
        'username': 'testuser2',
        'email': 'testuser2@example.com',
        'password': 'password123',
        'full_name': 'Test User',
        'role': 'student'
    }
    response = requests.post('http://localhost:8000/api/auth/register', json=data)
    result = response.json()
    print("Status:", response.status_code)
    print("Response:", json.dumps(result, indent=2))
    token = result.get('access_token')
    
    if not token:
        print("Registration failed!")
        return
    
    # Test 2: Get QA contexts
    print("\n" + "=" * 50)
    print("Test 2: QA Contexts (with auth)")
    print("=" * 50)
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.get('http://localhost:8000/api/qa/contexts', headers=headers)
    result = response.json()
    print("Status:", response.status_code)
    print("Response:", json.dumps(result[:1] if result else result, indent=2))
    
    # Test 3: Ask a question
    print("\n" + "=" * 50)
    print("Test 3: Ask Question (QA)")
    print("=" * 50)
    qa_data = {
        'question': 'What is the minimum GPA to remain in good standing?',
        'context_id': 'academic_regulations'
    }
    response = requests.post('http://localhost:8000/api/qa/ask', json=qa_data, headers=headers)
    result = response.json()
    print("Status:", response.status_code)
    print("Response:", json.dumps(result, indent=2))
    
    # Test 4: Plagiarism check
    print("\n" + "=" * 50)
    print("Test 4: Plagiarism Check")
    print("=" * 50)
    plag_data = {
        'text_source': 'The cat sat on the mat and looked at the bird.',
        'text_target': 'A cat was sitting on the mat and watching the bird.',
        'threshold': 0.75
    }
    response = requests.post('http://localhost:8000/api/plagiarism/check', json=plag_data, headers=headers)
    result = response.json()
    print("Status:", response.status_code)
    print("Response:", json.dumps(result, indent=2))
    
    # Test 5: Dashboard stats (teacher only)
    print("\n" + "=" * 50)
    print("Test 5: Dashboard Stats (requires teacher role)")
    print("=" * 50)
    
    # Register as teacher
    teacher_data = {
        'username': 'teacher_test',
        'email': 'teacher_test@example.com',
        'password': 'password123',
        'full_name': 'Teacher',
        'role': 'teacher'
    }
    response = requests.post('http://localhost:8000/api/auth/register', json=teacher_data)
    teacher_result = response.json()
    teacher_token = teacher_result.get('access_token')
    
    if teacher_token:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get('http://localhost:8000/api/dashboard/stats', headers=headers)
        result = response.json()
        print("Status:", response.status_code)
        print("Response:", json.dumps(result, indent=2))
    else:
        print("Failed to get teacher token")
    
    print("\n" + "=" * 50)
    print("All tests completed!")
    print("=" * 50)

if __name__ == '__main__':
    test_api()
