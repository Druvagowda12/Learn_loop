"""
End-to-End DevSecOps & QA Automated Test Suite for LearnLoop
============================================================
Covers:
1. Public & Core Endpoints (Home, Topics, Repository, Favicon, Chatbot)
2. Authentication & RBAC (Student & Faculty Registration, Access Code Verification, Login/Logout)
3. Role-Based Access Control (Student denied /faculty -> redirected; Faculty allowed)
4. Trilingual Adaptive Quiz Flow (EN, KN, HI 4-options, submission, persistence to quiz_attempts, GET redirect)
5. Edge Cases (Empty inputs, duplicate email, missing consent, invalid IDs, method handling)
"""

import os
import json
import pytest
from app import app, db
from models import User, Topic, Question, Attempt, QuizAttempt, Resource, TopicProgress


def test_public_and_core_endpoints(client):
    """Verify public endpoints render cleanly, while Topics/Repository/Notes/Quiz require login."""
    # Home landing page (unauthenticated: must hide Topics & Quizzes and Repository navbar links)
    res_home = client.get('/')
    assert res_home.status_code == 200
    assert b"Learnloop" in res_home.data
    assert b"Mini Project Synopsis" not in res_home.data
    assert b"Project Team &amp; Guide" not in res_home.data
    assert b'href="/topics"' not in res_home.data
    assert b'href="/resources"' not in res_home.data

    # Unauthenticated direct access to Topics, Repository, Notes, and Quiz must redirect to /login
    for protected_path in ('/topics', '/resources', '/resource/1', '/quiz/1'):
        res_unauth = client.get(protected_path, follow_redirects=False)
        assert res_unauth.status_code == 302
        assert '/login' in res_unauth.headers.get('Location', '')

    # Authenticate as student1 -> Topics & Repository appear in navbar and return 200 OK
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    res_topics = client.get('/topics')
    assert res_topics.status_code == 200
    assert b"C Programming" in res_topics.data or b"Digital Electronics" in res_topics.data
    assert b'href="/topics"' in res_topics.data
    assert b'href="/resources"' in res_topics.data

    # Repository / Resources
    res_res = client.get('/resources')
    assert res_res.status_code == 200

    client.get('/logout')

    # Favicon route (prevent 404 asset noise)
    res_fav = client.get('/favicon.ico')
    assert res_fav.status_code == 200
    assert b"svg" in res_fav.data or res_fav.content_type.startswith("image/")

    # Chatbot API GET status check
    res_chat_get = client.get('/api/chat')
    assert res_chat_get.status_code == 200
    data_chat_get = res_chat_get.get_json()
    assert data_chat_get.get('status') == 'active'

    # Chatbot API query in English
    res_chat_en = client.post('/api/chat', json={'message': 'What is KVL?', 'lang': 'en'})
    assert res_chat_en.status_code == 200
    assert 'answer' in res_chat_en.get_json()

    # Chatbot API query in Kannada
    res_chat_kn = client.post('/api/chat', json={'message': 'ಕಲನಶಾಸ್ತ್ರ ಎಂದರೇನು?', 'lang': 'kn'})
    assert res_chat_kn.status_code == 200
    assert 'answer' in res_chat_kn.get_json()

    # Chatbot API query in Hindi
    res_chat_hi = client.post('/api/chat', json={'message': 'कलन क्या है?', 'lang': 'hi'})
    assert res_chat_hi.status_code == 200
    assert 'answer' in res_chat_hi.get_json()


def test_student_and_faculty_registration_and_auth(client):
    """Test full registration, faculty access code verification, and login/logout."""
    # 1. Successful Student Registration
    res_reg_student = client.post('/register', data={
        'name': 'Aarav Sharma',
        'email': 'aarav.sharma@example.edu',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': 'student',
        'preferred_language': 'en',
        'consent': 'on'
    }, follow_redirects=True)
    assert res_reg_student.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('role') == 'student'
        assert sess.get('user_name') == 'Aarav Sharma'

    # Logout
    res_logout = client.get('/logout', follow_redirects=True)
    assert res_logout.status_code == 200
    with client.session_transaction() as sess:
        assert 'user_id' not in sess

    # Student Login
    res_login = client.post('/login', data={
        'email': 'aarav.sharma@example.edu',
        'password': 'Password123!'
    }, follow_redirects=True)
    assert res_login.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('role') == 'student'

    client.get('/logout')

    # 2. Faculty Registration with WRONG Access Code -> 403 Forbidden
    res_faculty_fail = client.post('/register', data={
        'name': 'Prof Ramanujan',
        'email': 'prof.ramanujan@example.edu',
        'password': 'FacultyPassword123!',
        'confirm_password': 'FacultyPassword123!',
        'role': 'faculty',
        'faculty_access_code': 'WRONG_CODE_999',
        'preferred_language': 'en',
        'consent': 'on'
    })
    assert res_faculty_fail.status_code == 403
    assert b"Invalid Faculty Access Code" in res_faculty_fail.data

    # 3. Faculty Registration with CORRECT Access Code -> Success & Redirect to Faculty Portal
    expected_code = os.getenv('FACULTY_ACCESS_CODE', 'GECM@123').strip().strip('"').strip("'")
    res_faculty_ok = client.post('/register', data={
        'name': 'Prof Ramanujan',
        'email': 'prof.ramanujan@example.edu',
        'password': 'FacultyPassword123!',
        'confirm_password': 'FacultyPassword123!',
        'role': 'faculty',
        'faculty_access_code': expected_code,
        'preferred_language': 'en',
        'consent': 'on'
    }, follow_redirects=True)
    assert res_faculty_ok.status_code == 200
    assert b"Faculty Oversight Portal" in res_faculty_ok.data or b"Module Intervention Radar" in res_faculty_ok.data
    with client.session_transaction() as sess:
        assert sess.get('role') == 'faculty'


def test_rbac_access_control(client):
    """Test Role-Based Access Control on faculty routes."""
    # 1. Unauthenticated request to /faculty -> returns 403 Forbidden
    res_unauth_fac = client.get('/faculty')
    assert res_unauth_fac.status_code == 403

    # Unauthenticated request to /teacher -> redirects to /login
    res_unauth_teach = client.get('/teacher', follow_redirects=False)
    assert res_unauth_teach.status_code == 302
    assert '/login' in res_unauth_teach.headers.get('Location', '')

    # 2. Student logged in -> access to /faculty returns 403 Forbidden
    client.post('/login', data={
        'email': 'student1@demo.test',
        'password': 'learnloop123'
    })
    res_student_faculty = client.get('/faculty')
    assert res_student_faculty.status_code == 403

    # Student accessing /teacher redirects to /dashboard
    res_student_teacher = client.get('/teacher', follow_redirects=False)
    assert res_student_teacher.status_code == 302
    assert '/dashboard' in res_student_teacher.headers.get('Location', '')

    client.get('/logout')

    # 3. Faculty logged in -> access to /faculty and /teacher allowed (200 OK)
    client.post('/login', data={
        'email': 'teacher@demo.test',
        'password': 'learnloop123'
    })
    res_faculty = client.get('/faculty')
    assert res_faculty.status_code == 200
    assert b"Faculty Oversight Portal" in res_faculty.data or b"Intervention Radar" in res_faculty.data

    res_teacher = client.get('/teacher')
    assert res_teacher.status_code == 200


def test_trilingual_quiz_flow_and_persistence(client):
    """Test 4-option questions in en/kn/hi, quiz submission, persistence to quiz_attempts, and GET redirect."""
    client.post('/login', data={
        'email': 'student1@demo.test',
        'password': 'learnloop123'
    })

    # Test question API in English, Kannada, and Hindi
    for lang in ['en', 'kn', 'hi']:
        res_q = client.get(f'/api/quiz/1/questions?lang={lang}')
        assert res_q.status_code == 200
        data = res_q.get_json()
        assert 'questions' in data
        assert len(data['questions']) == 10
        for q in data['questions']:
            # Strictly 4 options
            assert 'options' in q
            assert set(q['options'].keys()) == {'A', 'B', 'C', 'D'}
            assert 'E' not in q['options']

    # Submit Quiz via POST
    with app.app_context():
        questions = Question.query.filter_by(topic_id=1).all()
        sub_data = {'difficulty_mix': '4 easy, 4 medium, 2 hard'}
        for q in questions[:10]:
            sub_data[f'q_{q.id}'] = q.correct_option

    res_submit = client.post('/quiz/1/submit', data=sub_data)
    assert res_submit.status_code == 200
    assert b"Quiz Complete" in res_submit.data or b"Results" in res_submit.data or b"Performance Summary" in res_submit.data

    # Verify record was stored in Neon / SQLAlchemy QuizAttempt table
    with app.app_context():
        u = User.query.filter_by(email='student1@demo.test').first()
        qa = QuizAttempt.query.filter_by(user_id=u.id).order_by(QuizAttempt.id.desc()).first()
        assert qa is not None
        assert qa.topic is not None
        assert qa.score_percent is not None
        assert qa.difficulty == '4 easy, 4 medium, 2 hard'

    # Refreshing or directly navigating via GET to /quiz/1/submit safely redirects to /quiz/1
    res_get_submit = client.get('/quiz/1/submit', follow_redirects=False)
    assert res_get_submit.status_code == 302
    assert '/quiz/1' in res_get_submit.headers.get('Location', '')


def test_edge_cases_and_error_handling(client):
    """Test empty forms, missing consent, duplicate emails, invalid IDs, and invalid method handling."""
    # 1. Empty registration inputs
    res_empty = client.post('/register', data={
        'name': '',
        'email': '',
        'password': '',
        'consent': 'on'
    })
    assert res_empty.status_code == 200
    assert b"Please fill in all required fields" in res_empty.data

    # 2. Missing consent checkbox
    res_no_consent = client.post('/register', data={
        'name': 'Test User',
        'email': 'noconsent@example.com',
        'password': 'ValidPassword123!',
        'confirm_password': 'ValidPassword123!',
        'consent': ''
    })
    assert res_no_consent.status_code == 200
    assert b"academic data consent" in res_no_consent.data

    # 3. Duplicate email registration redirects to login
    res_dup = client.post('/register', data={
        'name': 'Duplicate User',
        'email': 'student1@demo.test',
        'password': 'ValidPassword123!',
        'confirm_password': 'ValidPassword123!',
        'consent': 'on'
    }, follow_redirects=False)
    assert res_dup.status_code == 302
    assert '/login' in res_dup.headers.get('Location', '')

    # 4. Non-existent topic returns clean 404
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})
    res_404_quiz = client.get('/quiz/999999')
    assert res_404_quiz.status_code == 404
    assert b"404" in res_404_quiz.data

    # 5. Non-existent resource returns clean 404
    res_404_res = client.get('/resource/999999')
    assert res_404_res.status_code == 404

    # 6. GET on /api/set-api-key returns JSON status (no 405 error)
    res_key_get = client.get('/api/set-api-key')
    assert res_key_get.status_code == 200
    assert 'has_key' in res_key_get.get_json()

    # 7. GET on /faculty/clear-student-data safely redirects (no 405 error)
    client.post('/login', data={'email': 'teacher@demo.test', 'password': 'learnloop123'})
    res_clear_get = client.get('/faculty/clear-student-data', follow_redirects=False)
    assert res_clear_get.status_code == 302


def test_faculty_student_data_management_reset_and_remove(client):
    """Test explicit child record deletion, foreign key safety, and rollback handling for reset_student and delete_student."""
    from models import AttemptAnswer, TopicProgress, ResourceView, LessonProgress, Certificate

    # 1. Ensure test student 'leo' exists with active attempts and progress
    with app.app_context():
        student = User.query.filter_by(email='leo@student.test').first()
        if not student:
            student = User(
                name='Leo Test',
                email='leo@student.test',
                role='student',
                preferred_language='en'
            )
            student.set_password('password123')
            db.session.add(student)
            db.session.commit()

        student_id = student.id

        # Add sample attempt and answer
        att = Attempt(user_id=student_id, topic_id=1, score_pct=80.0, difficulty_mix='adaptive')
        db.session.add(att)
        db.session.commit()

        q = Question.query.filter_by(topic_id=1).first()
        if q:
            ans = AttemptAnswer(attempt_id=att.id, question_id=q.id, chosen_option='A', is_correct=True)
            db.session.add(ans)

        # Add QuizAttempt, LessonProgress, and TopicProgress
        qa = QuizAttempt(user_id=student_id, subject='C Programming', topic='Functions', difficulty='medium', score_percent=80.0)
        db.session.add(qa)

        tp = TopicProgress(user_id=student_id, topic_id=1, mastery_level='Medium', mastery_pct=80.0)
        db.session.add(tp)

        db.session.commit()

    # 2. Log in as faculty
    client.post('/login', data={'email': 'teacher@demo.test', 'password': 'learnloop123'})

    # 3. Trigger Reset Data for student
    res_reset = client.post('/faculty/clear-student-data', data={
        'action': 'reset_student',
        'student_id': student_id
    }, follow_redirects=True)
    assert res_reset.status_code == 200
    assert b"reset to zero successfully" in res_reset.data or b"records for student" in res_reset.data

    with app.app_context():
        # User still exists, but all attempt/progress records are wiped clean
        u = db.session.get(User, student_id)
        assert u is not None
        assert Attempt.query.filter_by(user_id=student_id).count() == 0
        assert QuizAttempt.query.filter_by(user_id=student_id).count() == 0
        assert TopicProgress.query.filter_by(user_id=student_id).count() == 0

    # 4. Trigger Remove Student
    res_delete = client.post('/faculty/clear-student-data', data={
        'action': 'delete_student',
        'student_id': student_id
    }, follow_redirects=True)
    assert res_delete.status_code == 200
    assert b"removed successfully" in res_delete.data

    with app.app_context():
        assert db.session.get(User, student_id) is None


def test_trilingual_study_notes_reader(client):
    """Verify that resource study notes require login and render cleanly across EN, KN, and HI."""
    with app.app_context():
        note = Resource.query.filter_by(type='notes').first()
        assert note is not None
        note_id = note.id

    # Unauthenticated access redirects to login
    res_unauth = client.get(f'/resource/{note_id}?lang=en', follow_redirects=False)
    assert res_unauth.status_code == 302
    assert '/login' in res_unauth.headers.get('Location', '')

    # Authenticate before reading study notes
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    # Test English
    res_en = client.get(f'/resource/{note_id}?lang=en')
    assert res_en.status_code == 200
    assert b"English Version Active" in res_en.data or b"English" in res_en.data
    assert b"study-notes-body" in res_en.data

    # Test Kannada
    res_kn = client.get(f'/resource/{note_id}?lang=kn')
    assert res_kn.status_code == 200
    assert b"study-notes-body" in res_kn.data

    # Test Hindi
    res_hi = client.get(f'/resource/{note_id}?lang=hi')
    assert res_hi.status_code == 200
    assert b"study-notes-body" in res_hi.data


def test_faculty_study_notes_crud(client):
    """Verify that faculty can edit existing study notes and create new ones, while students are blocked."""
    with app.app_context():
        note = Resource.query.filter_by(type='notes').first()
        assert note is not None
        note_id = note.id

    # 1. Unauthenticated or student access should be blocked (403)
    res_blocked = client.get(f'/faculty/notes/edit/{note_id}')
    assert res_blocked.status_code == 403

    # Student logged in
    client.post('/login', data={'email': 'student@demo.test', 'password': 'learnloop123'})
    res_student_blocked = client.get(f'/faculty/notes/edit/{note_id}')
    assert res_student_blocked.status_code == 403
    client.get('/logout')

    # 2. Faculty logged in can access editor
    client.post('/login', data={'email': 'teacher@demo.test', 'password': 'learnloop123'})
    res_faculty_get = client.get(f'/faculty/notes/edit/{note_id}')
    assert res_faculty_get.status_code == 200
    assert b"Edit Notes" in res_faculty_get.data

    # 3. Faculty POST edit
    res_faculty_post = client.post(f'/faculty/notes/edit/{note_id}', data={
        'difficulty': 'hard',
        'target_level': 'high',
        'title': 'Updated Comprehensive Study Notes',
        'title_kn': 'ನವೀಕರಿಸಿದ ಸಮಗ್ರ ಟಿಪ್ಪಣಿಗಳು',
        'title_hi': 'अद्यतनित व्यापक अध्ययन नोट्स',
        'description': 'Updated description for testing.',
        'description_kn': 'ಕನ್ನಡ ವಿವರಣೆ',
        'description_hi': 'हिन्दी विवरण',
        'content': '### 1. Detailed Concept Explanation\nUpdated content text for test.',
        'content_kn': '### 1. ವಿವರವಾದ ಪರಿಕಲ್ಪನೆ ವಿವರಣೆ\nಕನ್ನಡ ಪಠ್ಯ.',
        'content_hi': '### 1. विस्तृत अवधारणा व्याख्या\nहिन्दी पाठ।'
    }, follow_redirects=True)
    assert res_faculty_post.status_code == 200
    assert b"updated successfully" in res_faculty_post.data

    with app.app_context():
        updated_note = db.session.get(Resource, note_id)
        assert updated_note.title == 'Updated Comprehensive Study Notes'
        assert updated_note.difficulty == 'hard'
        # Restore difficulty so subsequent tier-count tests stay deterministic
        updated_note.difficulty = 'easy'
        db.session.commit()

    # 4. Faculty create new note
    res_create_get = client.get('/faculty/notes/create')
    assert res_create_get.status_code == 200

    res_create_post = client.post('/faculty/notes/create', data={
        'topic_id': 1,
        'difficulty': 'medium',
        'target_level': 'medium',
        'title': 'New Test Study Note',
        'title_kn': 'ಹೊಸ ಟಿಪ್ಪಣಿ',
        'title_hi': 'नया नोट',
        'content': 'Test content in English',
        'content_kn': 'ಕನ್ನಡ ಪಠ್ಯ',
        'content_hi': 'हिन्दी पाठ'
    }, follow_redirects=True)
    assert res_create_post.status_code == 200

    with app.app_context():
        created = Resource.query.filter_by(title='New Test Study Note').first()
        assert created is not None
        assert created.topic_id == 1


def test_quiz_results_to_notes_navigation_and_restoration(client):
    """Verify quiz results persistence, ?source=quiz-results tracking, Notes Reader links, and results restoration."""
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    with app.app_context():
        topic = Topic.query.filter_by(name='Pointers and Memory').first()
        assert topic is not None
        topic_id = topic.id
        questions = Question.query.filter_by(topic_id=topic_id).all()[:10]
        notes_res = Resource.query.filter_by(topic_id=topic_id, type='notes').first()
        assert notes_res is not None
        notes_id = notes_res.id

        # Submit with wrong answers so Low mastery recommends notes & video
        sub_data = {'difficulty_mix': '6 easy, 3 medium, 1 hard'}
        for q in questions:
            sub_data[f'q_{q.id}'] = 'B' if q.correct_option != 'B' else 'A'

    # 1. Submit quiz -> results page includes sessionStorage persistence & ?source=quiz-results links
    res_submit = client.post(f'/quiz/{topic_id}/submit', data=sub_data)
    assert res_submit.status_code == 200
    assert b"learnloop_quiz_result_" in res_submit.data
    assert b"sessionStorage.setItem" in res_submit.data
    expected_notes_link = f"/resource/{notes_id}?source=quiz-results&amp;topic_id={topic_id}".encode()
    expected_notes_link_raw = f"/resource/{notes_id}?source=quiz-results&topic_id={topic_id}".encode()
    assert expected_notes_link in res_submit.data or expected_notes_link_raw in res_submit.data

    # 2. Open Notes Reader from Quiz Results (?source=quiz-results&topic_id=...)
    res_from_quiz = client.get(f'/resource/{notes_id}?source=quiz-results&topic_id={topic_id}')
    assert res_from_quiz.status_code == 200
    assert b"Back to Quiz Recommendations" in res_from_quiz.data
    assert f"/quiz/{topic_id}/results".encode() in res_from_quiz.data
    assert b"Watch Recommended Video" in res_from_quiz.data or b"Next Recommended Resource" in res_from_quiz.data
    assert b"Back to Repository" not in res_from_quiz.data

    # 3. Clicking Back to Quiz Recommendations restores full quiz results & recommendations
    res_restored = client.get(f'/quiz/{topic_id}/results')
    assert res_restored.status_code == 200
    assert b"Recommended Learning Materials" in res_restored.data
    assert b"Detailed Question Review" in res_restored.data
    assert b"learnloop_quiz_result_" in res_restored.data

    # 4. Opening Notes normally from Repository (no source=quiz-results) keeps Back to Repository unchanged
    res_from_repo = client.get(f'/resource/{notes_id}')
    assert res_from_repo.status_code == 200
    assert b"Back to Repository" in res_from_repo.data
    assert b"Back to Quiz Recommendations" not in res_from_repo.data


def test_in_app_video_modal_integration(client):
    """Verify video modal partial, openVideoModal bindings, and YouTube nocookie converter."""
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    with app.app_context():
        topic = Topic.query.filter_by(name='Pointers and Memory').first()
        assert topic is not None
        topic_id = topic.id
        questions = Question.query.filter_by(topic_id=topic_id).all()[:10]
        notes_res = Resource.query.filter_by(topic_id=topic_id, type='notes').first()
        notes_id = notes_res.id

        sub_data = {'difficulty_mix': '6 easy, 3 medium, 1 hard'}
        for q in questions:
            sub_data[f'q_{q.id}'] = 'B' if q.correct_option != 'B' else 'A'

    # 1. Quiz Results renders video modal and Open Video Stream calls openVideoModal(...)
    res_submit = client.post(f'/quiz/{topic_id}/submit', data=sub_data)
    assert res_submit.status_code == 200
    assert b'id="video-player-modal"' in res_submit.data
    assert b'id="video-modal-iframe"' in res_submit.data
    assert b"openVideoModal(" in res_submit.data
    assert b"Open Video Stream" in res_submit.data

    # 2. Notes Reader from quiz-results renders Watch Recommended Video calling openVideoModal(...)
    res_notes = client.get(f'/resource/{notes_id}?source=quiz-results&topic_id={topic_id}')
    assert res_notes.status_code == 200
    assert b'id="video-player-modal"' in res_notes.data
    assert b"Watch Recommended Video" in res_notes.data
    assert b"openVideoModal(" in res_notes.data

    # 3. Verify script.js includes youtube-nocookie embed converter and close cleanup
    res_js = client.get('/static/script.js')
    assert res_js.status_code == 200
    assert b"function openVideoModal" in res_js.data
    assert b"https://www.youtube-nocookie.com/embed/" in res_js.data
    assert b"closeVideoModal" in res_js.data
    assert b"Escape" in res_js.data

    # 4. Repository (/resources) video cards open inside video modal with notes & quiz URLs
    res_repo = client.get('/resources?type=video')
    assert res_repo.status_code == 200
    assert b'id="video-player-modal"' in res_repo.data
    assert b"Watch Video Lecture" in res_repo.data
    assert b"openVideoModal(" in res_repo.data
    assert b"data-notes-url=" in res_repo.data
    assert b"data-retry-url=" in res_repo.data
    assert b"Search YouTube Lecture" not in res_repo.data


def test_faculty_notes_manager_tiers_badges_and_ai_draft(client):
    """Verify clean Ready/Empty badges (no char counts), Easy/Medium/Hard tabs, and AI draft generation."""
    # 1. Verify all 3 difficulty tiers (14 each = 42 total) are seeded without duplicates
    with app.app_context():
        easy_count = Resource.query.filter_by(type='notes', difficulty='easy').count()
        med_count = Resource.query.filter_by(type='notes', difficulty='medium').count()
        hard_count = Resource.query.filter_by(type='notes', difficulty='hard').count()
        assert easy_count >= 14
        assert med_count >= 14
        assert hard_count >= 14

    # 2. Unauthenticated user blocked from AI draft generator
    res_unauth = client.post('/faculty/notes/generate-draft', json={'topic_id': 1, 'difficulty': 'medium'})
    assert res_unauth.status_code == 403

    # 3. Faculty dashboard renders clean Ready/Empty badges without char counts and difficulty filter tabs
    client.post('/login', data={'email': 'teacher@demo.test', 'password': 'learnloop123'})
    res_fac = client.get('/faculty')
    assert res_fac.status_code == 200
    assert b"chars)" not in res_fac.data
    assert b"Ready" in res_fac.data
    assert b"data-diff-tab=\"all\"" in res_fac.data
    assert b"data-diff-tab=\"easy\"" in res_fac.data
    assert b"data-diff-tab=\"medium\"" in res_fac.data
    assert b"data-diff-tab=\"hard\"" in res_fac.data

    # 4. Edit Notes page has Auto-Generate Draft with AI button and endpoint returns trilingual draft
    with app.app_context():
        med_note = Resource.query.filter_by(type='notes', difficulty='medium').first()
        assert med_note is not None
        med_id = med_note.id

    res_edit = client.get(f'/faculty/notes/edit/{med_id}')
    assert res_edit.status_code == 200
    assert b"Auto-Generate Draft with AI" in res_edit.data

    res_draft = client.post('/faculty/notes/generate-draft', json={
        'topic_id': 1,
        'difficulty': 'hard',
        'target_level': 'high'
    })
    assert res_draft.status_code == 200
    data = res_draft.get_json()
    assert data['success'] is True
    for field in ('title', 'title_kn', 'title_hi', 'content', 'content_kn', 'content_hi'):
        assert data['draft'].get(field)


def test_grounded_svg_diagrams_in_notes_and_quizzes(client):
    """Verify grounded inline <svg> diagrams render in white cards for Circuit Analysis & Digital Electronics."""
    with app.app_context():
        ohm_topic = Topic.query.filter_by(name="Ohm's & Kirchhoff's Laws").first()
        bool_topic = Topic.query.filter_by(name="Boolean Algebra & Logic Simplification").first()
        assert ohm_topic is not None
        assert bool_topic is not None

        ohm_svgs = Question.query.filter_by(topic_id=ohm_topic.id).filter(Question.diagram_svg.isnot(None)).all()
        bool_svgs = Question.query.filter_by(topic_id=bool_topic.id).filter(Question.diagram_svg.isnot(None)).all()
        assert len(ohm_svgs) >= 2
        assert len(bool_svgs) >= 2
        assert all('<svg' in q.diagram_svg for q in ohm_svgs + bool_svgs)

        med_note = Resource.query.filter_by(topic_id=ohm_topic.id, type='notes', difficulty='medium').first()
        assert med_note is not None
        assert '<svg' in (med_note.content or '')
        assert '<svg' in (med_note.content_kn or '')
        assert '<svg' in (med_note.content_hi or '')
        note_id = med_note.id
        ohm_tid = ohm_topic.id

    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    # Notes reader wraps inline SVG in clean white figure card across EN, KN, and HI
    for lang in ('en', 'kn', 'hi'):
        res_note = client.get(f'/resource/{note_id}?lang={lang}')
        assert res_note.status_code == 200
        assert b'svg-figure-card' in res_note.data
        assert b'background: #ffffff; border: 1px solid #e5e7eb;' in res_note.data
        assert b'<svg' in res_note.data

    # Quiz view renders white diagram card above question when questions have diagram_svg
    res_quiz = client.get(f'/quiz/{ohm_tid}?difficulty=medium')
    assert res_quiz.status_code == 200
    assert b'quiz-diagram-card' in res_quiz.data
    assert b'<svg' in res_quiz.data


def test_challenge_practice_sets_grounded_and_collapsible(client):
    """Verify all 14 Challenge Practice sets replace generic templates, render <h3> cleanly, and wrap solutions in collapsible <details>."""
    from app import render_notes_markdown

    with app.app_context():
        practice_rows = Resource.query.filter_by(type='practice').all()
        assert len(practice_rows) == 14

        for res in practice_rows:
            for lang, md_text in (('en', res.content), ('kn', res.content_kn), ('hi', res.content_hi)):
                assert md_text, f"Missing {lang} practice content for resource {res.id}"
                assert '20% variation' not in md_text
                rendered = render_notes_markdown(md_text)
                assert '<h3 ' in rendered, f"Missing <h3> heading in {res.title} ({lang})"
                assert ':::solution' not in rendered and ':::' not in rendered
                assert rendered.count('<details class="solution-toggle') == 3

        sample_id = practice_rows[0].id
        circuit_prac = (
            Resource.query.join(Topic)
            .filter(Topic.name == "Ohm's & Kirchhoff's Laws", Resource.type == 'practice')
            .first()
        )
        assert circuit_prac is not None
        circuit_prac_id = circuit_prac.id

    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    for lang, expected_label in (
        ('en', 'Show Step-by-Step Solution'.encode('utf-8')),
        ('kn', 'ಹಂತ-ಹಂತದ ಪರಿಹಾರವನ್ನು ತೋರಿಸಿ'.encode('utf-8')),
        ('hi', 'चरण-दर-चरण समाधान दिखाएं'.encode('utf-8')),
    ):
        client.get(f'/set_language/{lang}', follow_redirects=False)
        resp = client.get(f'/resource/{sample_id}')
        assert resp.status_code == 200
        assert b'<details class="solution-toggle' in resp.data
        assert expected_label in resp.data
        assert b'# Practice Exercises:' not in resp.data

    client.get('/set_language/en', follow_redirects=False)
    resp_circuit = client.get(f'/resource/{circuit_prac_id}')
    assert resp_circuit.status_code == 200
    assert b'<svg' in resp_circuit.data


def test_katex_setup_and_clean_math_list_rendering(client):
    """Verify global KaTeX scripts, preserved $ / $$ delimiters across all 4 subjects, and nested bullet rendering."""
    from app import render_notes_markdown
    from models import Subject

    with app.app_context():
        subjects = Subject.query.order_by(Subject.id.asc()).all()
        assert len(subjects) == 4
        sample_res_ids = []
        for s in subjects:
            t = Topic.query.filter_by(subject_id=s.id).first()
            r_prac = Resource.query.filter_by(topic_id=t.id, type='practice').first()
            r_notes = Resource.query.filter_by(topic_id=t.id, type='notes', difficulty='hard').first()
            assert r_prac is not None and r_notes is not None
            sample_res_ids.extend([r_prac.id, r_notes.id])

            # Ensure KaTeX delimiters stay intact (not stripped into raw monospace pills) and nested bullets parse into <ul>/<li>
            for res_obj in (r_prac, r_notes):
                for fld in (res_obj.content, res_obj.content_kn, res_obj.content_hi):
                    rendered = render_notes_markdown(fld)
                    assert 'font-mono bg-amber-100/70' not in rendered
                    assert '<br>- ' not in rendered
                    if '$$' in fld:
                        assert 'katex-display-card' in rendered and '$$' in rendered
                    if '$' in fld:
                        assert '$' in rendered

    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    # Verify global KaTeX CSS/JS and dynamic toggle re-render hook on sample pages across all 4 subjects
    for rid in sample_res_ids:
        resp = client.get(f'/resource/{rid}')
        assert resp.status_code == 200
        assert b'katex.min.css' in resp.data
        assert b'auto-render.min.js' in resp.data
        assert b'window.renderLearnloopMath' in resp.data
        assert b"addEventListener('toggle'" in resp.data


def test_quiz_progress_bar_and_confetti_threshold(client):
    """Verify sleek animated quiz progress bar and >=80% celebration confetti + Topic Mastered badge."""
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    with app.app_context():
        topic = Topic.query.first()
        tid = topic.id
        qs = Question.query.filter_by(topic_id=tid).limit(10).all()
        assert len(qs) >= 5
        correct_payload = {f'q_{q.id}': q.correct_option for q in qs}
        wrong_payload = {
            f'q_{q.id}': next(opt for opt in ('A', 'B', 'C', 'D') if opt != q.correct_option)
            for q in qs
        }

    # 1. Quiz taking page renders 8px pill track, gradient bar, smooth CSS transition, and % label
    res_take = client.get(f'/quiz/{tid}')
    assert res_take.status_code == 200
    assert b'quiz-progress-container' in res_take.data
    assert b'quiz-progress-pct' in res_take.data
    assert b'height: 8px;' in res_take.data
    assert b'transition: width 0.35s ease;' in res_take.data
    assert b'#1b4332' in res_take.data and b'#d4af37' in res_take.data

    # 2. Scoring < 80% (0%) omits Topic Mastered! badge and keeps finalScore < 80 guard
    res_low = client.post(f'/quiz/{tid}/submit', data=wrong_payload)
    assert res_low.status_code == 200
    assert b'Topic Mastered!' not in res_low.data
    assert b'data-score="0' in res_low.data

    # 3. Scoring >= 80% (100%) shows Topic Mastered! badge and loads canvas-confetti CDN with brand colors
    res_high = client.post(f'/quiz/{tid}/submit', data=correct_payload)
    assert res_high.status_code == 200
    assert b'Topic Mastered!' in res_high.data
    assert b'canvas-confetti' in res_high.data
    assert b"['#1b4332', '#2d6a4f', '#d4af37', '#f4d35e']" in res_high.data
    assert b'data-score="100' in res_high.data


def test_micro_interactions_and_skeleton_loaders(client):
    """Verify card hover lift, tactile press CSS, modalFadeIn, warm shimmer skeletons, and reduced-motion rules."""
    res_css = client.get('/static/style.css')
    assert res_css.status_code == 200
    for token in (
        b'translateY(-3px)',
        b'scale(0.98)',
        b'@keyframes modalFadeIn',
        b'@keyframes shimmer',
        b'.skeleton-card',
        b'.skeleton-line',
        b'prefers-reduced-motion: reduce',
    ):
        assert token in res_css.data

    res_js = client.get('/static/script.js')
    assert res_js.status_code == 200
    assert b'skeleton-card' in res_js.data
    assert b'skeleton-line' in res_js.data
    assert b'showSectionSkeleton' in res_js.data
    assert b'modal-dialog-animate' in res_js.data

    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})
    for path, marker in (
        ('/topics', b'modal-dialog-animate'),
        ('/dashboard', b'global-page-skeleton'),
        ('/resources', b'resources-skeleton-grid'),
        ('/resource/1', b'notes-skeleton-loader'),
        ('/quiz/1', b'quiz-skeleton-loader'),
    ):
        resp = client.get(path)
        assert resp.status_code == 200
        assert marker in resp.data


def test_global_loading_animations_system(client):
    """Verify global 3px top loader, .btn-spinner CSS, pageshow reset, submit listener, and fetch wrapper."""
    res_css = client.get('/static/style.css')
    assert res_css.status_code == 200
    for token in (
        b'#global-top-loader',
        b'height: 3px;',
        b'z-index: 9999;',
        b'linear-gradient(90deg, #1b4332, #d4af37)',
        b'.btn-spinner',
        b'@keyframes btnSpin',
    ):
        assert token in res_css.data

    res_js = client.get('/static/script.js')
    assert res_js.status_code == 200
    for token in (
        b'window.LearnloopLoader',
        b'beforeunload',
        b'pageshow',
        b'restoreLoadingButtons',
        b'hookGlobalFetch',
        b'Submitting...',
        b'Loading...',
    ):
        assert token in res_js.data

    for public_path in ('/', '/login'):
        resp = client.get(public_path)
        assert resp.status_code == 200
        assert b'id="global-top-loader"' in resp.data

    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})
    for auth_path in ('/topics', '/resources', '/resource/1', '/quiz/1', '/dashboard'):
        resp = client.get(auth_path)
        assert resp.status_code == 200
        assert b'id="global-top-loader"' in resp.data


def test_year_semester_cohort_linking(client):
    """Faculty analytics stay inside the assigned year and semester."""
    res_form = client.get('/register')
    assert res_form.status_code == 200
    assert b'name="study_year"' in res_form.data
    assert b'name="semester"' in res_form.data
    assert b'8th Sem' in res_form.data
    assert b'syncYearFromSemester' in res_form.data
    assert b'Assigned Year & Semester' in res_form.data

    expected_code = os.getenv('FACULTY_ACCESS_CODE', 'GECM@123').strip().strip('"').strip("'")

    res_in = client.post('/register', data={
        'name': 'Meera Cohort',
        'email': 'meera.cohort@example.edu',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': 'student',
        'study_year': '1st Year',
        'semester': '7th Sem',
        'preferred_language': 'en',
        'consent': 'on',
    }, follow_redirects=True)
    assert res_in.status_code == 200

    client.get('/logout')
    res_out = client.post('/register', data={
        'name': 'Outsider Cohort',
        'email': 'outsider.cohort@example.edu',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': 'student',
        'study_year': '1st Year',
        'semester': '1st Sem',
        'preferred_language': 'en',
        'consent': 'on',
    }, follow_redirects=True)
    assert res_out.status_code == 200

    with app.app_context():
        meera = User.query.filter_by(email='meera.cohort@example.edu').first()
        outsider = User.query.filter_by(email='outsider.cohort@example.edu').first()
        assert meera.study_year == '4th Year'
        assert meera.semester == '7th Sem'
        assert outsider.study_year == '1st Year'
        assert outsider.semester == '1st Sem'
        topic = Topic.query.first()
        db.session.add(Attempt(
            user_id=meera.id, topic_id=topic.id, score_pct=73.3, difficulty_mix='cohort'
        ))
        db.session.add(QuizAttempt(
            user_id=meera.id, subject='C Programming', topic=topic.name,
            difficulty='medium', score_percent=73.3, weak_topics='Pointers'
        ))
        db.session.add(TopicProgress(
            user_id=meera.id, topic_id=topic.id, mastery_level='Low', mastery_pct=73.3
        ))
        db.session.add(Attempt(
            user_id=outsider.id, topic_id=topic.id, score_pct=17.7, difficulty_mix='other'
        ))
        db.session.commit()

    client.get('/logout')
    res_fac = client.post('/register', data={
        'name': 'Prof Cohort',
        'email': 'prof.cohort@example.edu',
        'password': 'FacultyPassword123!',
        'confirm_password': 'FacultyPassword123!',
        'role': 'faculty',
        'faculty_access_code': expected_code,
        'study_year': '4th Year',
        'semester': '7th Sem',
        'preferred_language': 'en',
        'consent': 'on',
    }, follow_redirects=True)
    assert res_fac.status_code == 200
    assert b'Prof Cohort' in res_fac.data
    assert b'Cohort: 4th Year' in res_fac.data
    assert '4th Year — 7th Semester'.encode() in res_fac.data
    assert b'Meera Cohort' in res_fac.data
    assert b'outsider.cohort@example.edu' not in res_fac.data
    assert b'73.3%' in res_fac.data
    assert b'17.7%' not in res_fac.data

    client.get('/logout')
    client.post('/login', data={
        'email': 'meera.cohort@example.edu',
        'password': 'Password123!',
    })
    res_dash = client.get('/dashboard')
    assert res_dash.status_code == 200
    assert b'Meera Cohort' in res_dash.data
    assert '4th Year — 7th Semester'.encode() in res_dash.data


def test_multimodal_learning_style_tracker(client):
    """Verify LearningInteraction logging, get_preferred_format, JS hooks, and dashboard/quiz badges."""
    from engine import get_preferred_format
    from models import LearningInteraction

    # 1. Unauthenticated /log-interaction redirects to /login
    res_unauth = client.post('/log-interaction', json={'format_type': 'video', 'topic_id': 1}, follow_redirects=False)
    assert res_unauth.status_code == 302

    # 2. Authenticate as student1 and log interactions
    client.post('/login', data={'email': 'student1@demo.test', 'password': 'learnloop123'})

    res_bad = client.post('/log-interaction', json={'format_type': 'audio', 'topic_id': 1})
    assert res_bad.status_code == 400

    for fmt in ('video', 'video', 'notes', 'chatbot'):
        res_ok = client.post('/log-interaction', json={'format_type': fmt, 'topic_id': 1})
        assert res_ok.status_code == 201
        payload = res_ok.get_json()
        assert payload['success'] is True

    with app.app_context():
        s1 = User.query.filter_by(email='student1@demo.test').first()
        pref = get_preferred_format(s1.id)
        assert pref['modality'] == 'Visual Learner'
        assert pref['counts']['video'] >= 2
        assert LearningInteraction.query.filter_by(user_id=s1.id).count() >= 4

    # 3. Dashboard displays Learning Style badge and Study Tip
    res_dash = client.get('/dashboard')
    assert res_dash.status_code == 200
    assert b'dashboard-learning-style-badge' in res_dash.data
    assert b'Visual Learner' in res_dash.data
    assert b'dashboard-remediation-tip' in res_dash.data

    # 4. Low-score quiz result displays Learning Style badge & personalized remediation tip
    with app.app_context():
        qs = Question.query.filter_by(topic_id=1).limit(5).all()
        wrong_payload = {
            f'q_{q.id}': next(opt for opt in ('A', 'B', 'C', 'D') if opt != q.correct_option)
            for q in qs
        }
    res_low = client.post('/quiz/1/submit', data=wrong_payload)
    assert res_low.status_code == 200
    assert b'quiz-learning-style-badge' in res_low.data
    assert b'quiz-style-remediation' in res_low.data
    assert b'Visual Learner' in res_low.data

    # 5. Frontend JS & study notes page wire logLearningStyle hooks
    res_js = client.get('/static/script.js')
    assert b'logLearningStyle' in res_js.data
    assert b'/log-interaction' in res_js.data
    res_note = client.get('/resource/1')
    assert res_note.status_code == 200
    assert b'notes-interaction-meta' in res_note.data




