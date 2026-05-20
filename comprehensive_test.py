#!/usr/bin/env python
"""Comprehensive API test suite"""
import requests
import json

def print_section(title):
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)

def test_full_workflow():
    base_url = "http://localhost:8000"
    
    # 1. Register as student
    print_section("1. REGISTER STUDENT")
    student_data = {
        'username': 'alice_student',
        'email': 'alice@university.edu',
        'password': 'SecurePass123!',
        'full_name': 'Alice Johnson',
        'role': 'student'
    }
    resp = requests.post(f"{base_url}/api/auth/register", json=student_data)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.json()}"
    student_token = resp.json()['access_token']
    print("✓ Student registered successfully")
    
    # 2. Register as teacher
    print_section("2. REGISTER TEACHER")
    teacher_data = {
        'username': 'bob_teacher',
        'email': 'bob@university.edu',
        'password': 'TeacherPass123!',
        'full_name': 'Bob Smith',
        'role': 'teacher'
    }
    resp = requests.post(f"{base_url}/api/auth/register", json=teacher_data)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.json()}"
    teacher_token = resp.json()['access_token']
    print("✓ Teacher registered successfully")
    
    # 3. Login
    print_section("3. LOGIN TEST")
    login_data = {'username': 'alice_student', 'password': 'SecurePass123!'}
    resp = requests.post(f"{base_url}/api/auth/login", json=login_data)
    assert resp.status_code == 200
    print("✓ Login successful")
    
    # 4. Get current user
    print_section("4. GET CURRENT USER")
    headers = {'Authorization': f'Bearer {student_token}'}
    resp = requests.get(f"{base_url}/api/auth/me", headers=headers)
    assert resp.status_code == 200
    user = resp.json()
    assert user['role'] == 'student'
    print(f"✓ Current user: {user['full_name']} ({user['role']})")
    
    # 5. Get QA contexts
    print_section("5. QA CONTEXTS")
    resp = requests.get(f"{base_url}/api/qa/contexts", headers=headers)
    assert resp.status_code == 200
    contexts = resp.json()
    print(f"✓ Found {len(contexts)} contexts:")
    for ctx in contexts:
        print(f"  - {ctx['title']} (id: {ctx['id']})")
    
    # 6. Ask a question
    print_section("6. ASK QUESTION (QA)")
    qa_payload = {
        'question': 'What is the minimum GPA to remain in good standing?',
        'context_id': 'academic_regulations'
    }
    resp = requests.post(f"{base_url}/api/qa/ask", json=qa_payload, headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"
    qa_result = resp.json()
    print(f"Question: {qa_result['question']}")
    print(f"Answer: {qa_result['answer']}")
    print(f"Confidence: {qa_result['confidence']*100:.1f}%")
    
    # 7. Get question history
    print_section("7. QUESTION HISTORY")
    resp = requests.get(f"{base_url}/api/qa/history", headers=headers)
    assert resp.status_code == 200
    history = resp.json()
    print(f"✓ Found {len(history)} question(s) in history")
    
    # 8. Plagiarism check
    print_section("8. PLAGIARISM CHECK")
    plag_payload = {
        'text_source': 'The university follows a credit-based system where students must complete a minimum of 120 credits to graduate.',
        'text_target': 'Students need to finish at least 120 credits according to the credit system used by the university.',
        'threshold': 0.75
    }
    resp = requests.post(f"{base_url}/api/plagiarism/check", json=plag_payload, headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"
    plag_result = resp.json()
    print(f"Overall similarity: {plag_result['overall_similarity']*100:.1f}%")
    print(f"Plagiarism percentage: {plag_result['plagiarism_percentage']:.1f}%")
    print(f"Flagged pairs: {len(plag_result['flagged_pairs'])}")
    
    # 9. Submit assignment
    print_section("9. SUBMIT ASSIGNMENT")
    submission_payload = {
        'title': 'Essay on Academic Integrity',
        'content': 'Academic integrity is the foundation of the university. Students are expected to maintain the highest standards of honesty in their work.'
    }
    resp = requests.post(f"{base_url}/api/plagiarism/submissions", json=submission_payload, headers=headers)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.json()}"
    submission = resp.json()
    submission_id = submission['id']
    print(f"✓ Assignment submitted (ID: {submission_id})")
    
    # 10. List submissions
    print_section("10. LIST SUBMISSIONS (STUDENT)")
    resp = requests.get(f"{base_url}/api/plagiarism/submissions", headers=headers)
    assert resp.status_code == 200
    submissions = resp.json()
    print(f"✓ Student has {len(submissions)} submission(s)")
    
    # 11. List submissions as teacher
    print_section("11. LIST SUBMISSIONS (TEACHER)")
    headers_teacher = {'Authorization': f'Bearer {teacher_token}'}
    resp = requests.get(f"{base_url}/api/plagiarism/submissions", headers=headers_teacher)
    assert resp.status_code == 200
    submissions_all = resp.json()
    print(f"✓ Teacher sees {len(submissions_all)} total submission(s)")
    
    # 12. Dashboard stats (teacher only)
    print_section("12. DASHBOARD STATS (TEACHER)")
    resp = requests.get(f"{base_url}/api/dashboard/stats", headers=headers_teacher)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"
    stats = resp.json()
    print(f"Total questions: {stats['total_questions']}")
    print(f"Total submissions: {stats['total_submissions']}")
    print(f"Checked submissions: {stats['checked_submissions']}")
    print(f"Avg plagiarism score: {stats['avg_plagiarism_score']}%")
    print(f"Total students: {stats['total_students']}")
    print(f"Total teachers: {stats['total_teachers']}")
    
    # 13. Top questions (teacher)
    print_section("13. TOP QUESTIONS (TEACHER)")
    resp = requests.get(f"{base_url}/api/dashboard/top-questions", headers=headers_teacher)
    assert resp.status_code == 200
    top_q = resp.json()
    print(f"✓ Found {len(top_q)} top question(s)")
    
    # 14. Recent activity (teacher)
    print_section("14. RECENT ACTIVITY (TEACHER)")
    resp = requests.get(f"{base_url}/api/dashboard/recent-activity", headers=headers_teacher)
    assert resp.status_code == 200
    activity = resp.json()
    print(f"✓ Found {len(activity)} recent activity item(s)")
    
    # 15. Student denied access to teacher endpoint
    print_section("15. ROLE-BASED ACCESS CONTROL (STUDENT CANNOT ACCESS TEACHER ENDPOINTS)")
    resp = requests.get(f"{base_url}/api/dashboard/stats", headers=headers)
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}"
    print("✓ Student correctly denied access to teacher-only endpoint")
    
    print_section("✅ ALL TESTS PASSED!")

if __name__ == '__main__':
    try:
        test_full_workflow()
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {type(e).__name__}: {e}")
        exit(1)
