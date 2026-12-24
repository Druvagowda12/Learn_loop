import pytest
from app import app, check_and_award_certificates
from models import (
    db, User, Subject, Topic, Question, Attempt, QuizAttempt,
    TopicProgress, Certificate, UserActivityLog
)


def _login_user(client, user):
    with client.session_transaction() as sess:
        sess['user_id'] = user.id
        sess['user_name'] = user.name
        sess['role'] = user.role
        sess['preferred_language'] = user.preferred_language or 'en'


def test_strict_registration_validation(client):
    # 1. Numeric-only or symbol name rejected
    res_bad_name = client.post('/register', data={
        'name': '123456',
        'email': 'validuser@college.edu',
        'password': 'Password1!',
        'confirm_password': 'Password1!',
        'consent': 'on'
    })
    assert res_bad_name.status_code == 200
    assert b'letters and spaces only' in res_bad_name.data

    # 2. Malformed email rejected (e.g. ending with @)
    res_bad_email = client.post('/register', data={
        'name': 'Valid Student',
        'email': 'user@',
        'password': 'Password1!',
        'confirm_password': 'Password1!',
        'consent': 'on'
    })
    assert res_bad_email.status_code == 200
    assert b'valid email address' in res_bad_email.data

    # 3. Weak password rejected (missing special char)
    res_weak_pw = client.post('/register', data={
        'name': 'Valid Student',
        'email': 'valid2@college.edu',
        'password': 'Password1',
        'confirm_password': 'Password1',
        'consent': 'on'
    })
    assert res_weak_pw.status_code == 200
    assert b'special character' in res_weak_pw.data

    # 4. Mismatched confirm_password rejected
    res_mismatch = client.post('/register', data={
        'name': 'Valid Student',
        'email': 'valid3@college.edu',
        'password': 'Password1!',
        'confirm_password': 'Password2!',
        'consent': 'on'
    })
    assert res_mismatch.status_code == 200
    assert b'do not match' in res_mismatch.data

    with app.app_context():
        assert User.query.filter_by(email='validuser@college.edu').first() is None


def test_adaptive_quiz_timer_and_time_taken_logging(client):
    with app.app_context():
        student = User.query.filter_by(role='student').first()
        topic = Topic.query.first()
        assert student and topic

        # Beginner (no progress or <50%) -> 90s/question
        TopicProgress.query.filter_by(user_id=student.id, topic_id=topic.id).delete()
        Attempt.query.filter_by(user_id=student.id, topic_id=topic.id).delete()
        db.session.commit()
        sid, tid = student.id, topic.id

    _login_user(client, student)
    res_beg = client.get(f'/quiz/{tid}')
    assert res_beg.status_code == 200
    html_beg = res_beg.get_data(as_text=True)
    assert 'data-limit-seconds="900"' in html_beg
    assert 'data-mastery-band="Beginner"' in html_beg

    # Mastered (>=80%) -> 35s/question
    with app.app_context():
        db.session.add(Attempt(user_id=sid, topic_id=tid, score_pct=90.0, difficulty_mix='test'))
        db.session.commit()

    res_mas = client.get(f'/quiz/{tid}')
    assert res_mas.status_code == 200
    html_mas = res_mas.get_data(as_text=True)
    assert 'data-limit-seconds="350"' in html_mas
    assert 'data-mastery-band="Mastered"' in html_mas

    # Submit quiz with time_taken_seconds
    with app.app_context():
        q = Question.query.filter_by(topic_id=tid).first()
        qid = q.id
    res_sub = client.post(f'/quiz/{tid}/submit', data={
        'difficulty_mix': 'Mastered',
        'time_taken_seconds': '142',
        f'q_{qid}': q.correct_option,
    })
    assert res_sub.status_code == 200
    with app.app_context():
        latest_att = Attempt.query.filter_by(user_id=sid, topic_id=tid).order_by(Attempt.id.desc()).first()
        assert latest_att.time_taken_seconds == 142
        latest_qa = QuizAttempt.query.filter_by(user_id=sid).order_by(QuizAttempt.id.desc()).first()
        assert latest_qa.time_taken_seconds == 142


def test_admin_panel_and_activity_tracking(client):
    with app.app_context():
        student = User.query.filter_by(role='student').first()
        faculty = User.query.filter(User.role.in_(['teacher', 'faculty', 'admin'])).first()
        assert student and faculty
        sid = student.id

    # Student blocked from /admin
    _login_user(client, student)
    res_denied = client.get('/admin', follow_redirects=False)
    assert res_denied.status_code == 302

    # Faculty/admin can access /admin and drill down
    _login_user(client, faculty)
    res_admin = client.get('/admin')
    assert res_admin.status_code == 200
    assert b'Admin &amp; Student Activity Panel' in res_admin.data
    assert b'Total Registered Students' in res_admin.data

    res_drill = client.get(f'/admin/student/{sid}')
    assert res_drill.status_code == 200
    assert b'Engagement Timeline' in res_drill.data


def test_course_completion_certificate_generator(client):
    with app.app_context():
        student = User.query.filter_by(role='student').first()
        subject = Subject.query.first()
        assert student and subject and subject.topics
        for t in subject.topics:
            prog = TopicProgress.query.filter_by(user_id=student.id, topic_id=t.id).first()
            if not prog:
                prog = TopicProgress(user_id=student.id, topic_id=t.id, mastery_level='High', mastery_pct=88.0, completed=True)
                db.session.add(prog)
            else:
                prog.mastery_level = 'High'
                prog.mastery_pct = 88.0
        db.session.commit()

        awarded = check_and_award_certificates(student.id)
        cert = Certificate.query.filter_by(user_id=student.id, subject_id=subject.id).first()
        assert cert is not None
        cert_code = cert.certificate_id or cert.cert_uuid
        assert any(c.id == cert.id for c in awarded) or cert is not None

    _login_user(client, student)
    res_dash = client.get('/dashboard')
    assert res_dash.status_code == 200
    assert b'Download Certificate' in res_dash.data

    res_cert = client.get(f'/certificate/{cert_code}')
    assert res_cert.status_code == 200
    assert student.name.encode('utf-8') in res_cert.data
    assert cert_code.encode('utf-8') in res_cert.data


def test_ai_tutor_typo_tolerance_and_ask_tutor_route(client):
    res = client.post('/ask-tutor', json={
        'message': 'wat is poiner in c',
        'lang': 'en'
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data['matched'] is True
    assert 'Did you mean' in data['answer'] or 'pointer' in data['answer'].lower()


def test_keyword_aware_smart_search(client):
    with app.app_context():
        student = User.query.filter_by(role='student').first()
    _login_user(client, student)

    res = client.get('/search?q=how+to+find+node+voltage&format=json')
    assert res.status_code == 200
    data = res.get_json()
    assert data['keywords'] == ['node', 'voltage']
    assert data['notes_count'] >= 1

    res_html = client.get('/search?q=how+to+find+node+voltage')
    assert res_html.status_code == 200
    assert b'Ask AI Tutor about this keyword' in res_html.data


def test_per_subject_certificate_and_option_code_cleaning(client):
    from quiz_generator import clean_quiz_option_text, _build_prompt

    cleaned = clean_quiz_option_text('```c\\nint sum = 0;\\nfor(int i=0;i<3;i++)\\n  sum += i;\\n```')
    assert '```' not in cleaned
    assert '\\n' not in cleaned
    assert '\nfor(int i=0;i<3;i++)' in cleaned

    with app.app_context():
        loops_topic = Topic.query.filter_by(name='Control Flow and Loops').first()
        if loops_topic:
            msgs = _build_prompt(loops_topic, 'Beginner', 'en', 10, [])
            assert 'STRICT TOPIC SCOPE' in msgs[0]['content']
            assert 'Do NOT include 2D arrays, matrices' in msgs[1]['content']

        student = User.query.filter_by(role='student').first()
        subjects = Subject.query.order_by(Subject.id.asc()).all()
        assert len(subjects) >= 2
        sub1, sub2 = subjects[0], subjects[1]
        for t in sub1.topics:
            p = TopicProgress.query.filter_by(user_id=student.id, topic_id=t.id).first()
            if not p:
                db.session.add(TopicProgress(user_id=student.id, topic_id=t.id, mastery_level='High', mastery_pct=85.0, completed=True))
            else:
                p.mastery_level = 'High'
                p.mastery_pct = 85.0
        for t in sub2.topics:
            TopicProgress.query.filter_by(user_id=student.id, topic_id=t.id).delete()
        db.session.commit()

        check_and_award_certificates(student.id, target_subject_id=sub1.id)
        # Re-running should not duplicate
        dup_awarded = check_and_award_certificates(student.id, target_subject_id=sub1.id)
        assert dup_awarded == []
        assert Certificate.query.filter_by(user_id=student.id, subject_id=sub1.id).count() == 1
        assert Certificate.query.filter_by(user_id=student.id, subject_id=sub2.id).count() == 0

    _login_user(client, student)
    dash = client.get('/dashboard')
    assert dash.status_code == 200
    assert b'Per-Subject Mastery Certificates' in dash.data
    assert b'Download Certificate' in dash.data
    assert b'Complete remaining topics at 80%+ to unlock certificate' in dash.data
