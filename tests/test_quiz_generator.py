"""
Unit & Integration Tests for Real-Time Mastery-Band-Linked AI Quiz Generator
============================================================================
Covers:
1. 10-question Groq JSON parsing, persistence to Question + SeenQuestion, and language mapping.
2. SHA-256 duplicate filtering against prior SeenQuestion history and within-batch duplicates.
3. Automatic seeded fallback / top-up when Groq fails, times out, or returns < 10 unique items.
4. Mastery band calibration helper (Beginner, Intermediate, Mastered) & /quiz/<topic_id> integration.
"""

import json
from unittest.mock import patch

from app import app
from engine import get_quiz_mastery_band
from models import Question, SeenQuestion, Topic, User, db
from quiz_generator import compute_question_hash, generate_band_linked_quiz


def _make_mock_questions(n: int, prefix: str = "AI Q", difficulty: str = "medium"):
    items = []
    for i in range(1, n + 1):
        items.append({
            "text": f"{prefix} #{i}: Compute R_eq for {i * 10} Ω in series with {i * 5} Ω?",
            "option_a": f"{i * 15} Ω",
            "option_b": f"{i * 5} Ω",
            "option_c": f"{i * 10} Ω",
            "option_d": f"{i * 20} Ω",
            "correct_option": "A",
            "difficulty": difficulty,
            "subtopic": "Series Equivalence",
            "explanation": f"Series sum is {i * 10} + {i * 5} = {i * 15} Ω.",
        })
    return {"questions": items}


def test_mastery_band_mapping():
    assert get_quiz_mastery_band(0.0) == "Beginner"
    assert get_quiz_mastery_band(49.9) == "Beginner"
    assert get_quiz_mastery_band(50.0) == "Intermediate"
    assert get_quiz_mastery_band(79.9) == "Intermediate"
    assert get_quiz_mastery_band(80.0) == "Mastered"
    assert get_quiz_mastery_band(100.0) == "Mastered"


def test_generate_band_linked_quiz_parses_10_json_and_saves(client):
    with app.app_context():
        user = User.query.filter_by(email="student1@demo.test").first()
        topic = Topic.query.filter_by(name="Arrays in C").first()
        assert user is not None and topic is not None

        initial_q_count = Question.query.filter_by(topic_id=topic.id).count()
        initial_seen_count = SeenQuestion.query.filter_by(user_id=user.id, topic_id=topic.id).count()
        mock_payload = _make_mock_questions(10, prefix="Dynamic Array Trace", difficulty="easy")

        with patch("quiz_generator.get_configured_api_key", return_value="gsk-mock-key"), \
             patch("quiz_generator._call_groq_json", return_value=mock_payload) as mock_groq:
            questions = generate_band_linked_quiz(
                user_id=user.id,
                topic_id=topic.id,
                mastery_band="Beginner",
                lang="en",
                count=10,
            )

        assert mock_groq.called
        assert len(questions) == 10
        assert Question.query.filter_by(topic_id=topic.id).count() == initial_q_count + 10
        seen = SeenQuestion.query.filter_by(user_id=user.id, topic_id=topic.id).order_by(SeenQuestion.id.asc()).all()
        assert len(seen) == initial_seen_count + 10
        assert all(s.mastery_band == "Beginner" and len(s.question_hash) == 64 for s in seen[-10:])


def test_sha256_deduplication_and_seeded_top_up(client):
    with app.app_context():
        user = User.query.filter_by(email="student1@demo.test").first()
        topic = Topic.query.filter_by(name="Ohm's & Kirchhoff's Laws").first()
        assert user is not None and topic is not None

        # Pre-seed a SeenQuestion for item #1 so SHA-256 hash filters it out
        mock_payload = _make_mock_questions(4, prefix="KVL Unique Loop", difficulty="medium")
        dup_text = mock_payload["questions"][0]["text"]
        db.session.add(
            SeenQuestion(
                user_id=user.id,
                topic_id=topic.id,
                mastery_band="Intermediate",
                question_hash=compute_question_hash("  " + dup_text.upper() + "  "),
                question_text=dup_text,
            )
        )
        # Also inject an intra-batch duplicate of item #2
        mock_payload["questions"].append(dict(mock_payload["questions"][1]))
        db.session.commit()

        before_q_count = Question.query.filter_by(topic_id=topic.id).count()

        with patch("quiz_generator.get_configured_api_key", return_value="gsk-mock-key"), \
             patch("quiz_generator._call_groq_json", return_value=mock_payload):
            questions = generate_band_linked_quiz(
                user_id=user.id,
                topic_id=topic.id,
                mastery_band="Intermediate",
                lang="en",
                count=10,
            )

        # Only 3 unique AI questions (#2, #3, #4) should be persisted; remaining 7 topped up from seeded DB
        assert Question.query.filter_by(topic_id=topic.id).count() == before_q_count + 3
        assert len(questions) == 10
        assert all(q.text != dup_text for q in questions)


def test_seeded_fallback_on_groq_failure_or_timeout(client):
    with app.app_context():
        user = User.query.filter_by(email="student2@demo.test").first()
        topic = Topic.query.filter_by(name="Matrices & Linear Systems").first()
        assert user is not None and topic is not None

        before_q_count = Question.query.filter_by(topic_id=topic.id).count()
        before_seen_count = SeenQuestion.query.filter_by(user_id=user.id, topic_id=topic.id).count()

        with patch("quiz_generator.get_configured_api_key", return_value="gsk-mock-key"), \
             patch("quiz_generator._call_groq_json", return_value=None):
            questions = generate_band_linked_quiz(
                user_id=user.id,
                topic_id=topic.id,
                mastery_band="Mastered",
                lang="hi",
                count=10,
            )

        assert Question.query.filter_by(topic_id=topic.id).count() == before_q_count
        assert len(questions) == 10
        assert len({q.id for q in questions}) == 10
        seen = SeenQuestion.query.filter_by(user_id=user.id, topic_id=topic.id).order_by(SeenQuestion.id.asc()).all()
        assert len(seen) == before_seen_count + 10
        assert all(s.mastery_band == "Mastered" for s in seen[-10:])


def test_code_box_styles_renderers_and_prompt_formatting(client):
    from quiz_generator import _build_prompt

    res_css = client.get("/static/style.css")
    assert res_css.status_code == 200
    for selector in (
        b".quiz-code-box",
        b"4px solid #0d9488",
        b".chat-code-wrapper",
        b".chat-code-header",
        b".chat-copy-btn",
        b".chat-code-box",
        b".chat-inline-code",
    ):
        assert selector in res_css.data

    res_js = client.get("/static/script.js")
    assert res_js.status_code == 200
    for fn_name in (
        b"formatSingleLineCode",
        b"formatQuizTextWithCode",
        b"copyChatCode",
        b"chat-code-wrapper",
        b"Copied!",
    ):
        assert fn_name in res_js.data

    with app.app_context():
        topic = Topic.query.filter_by(name="Arrays in C").first()
        msgs = _build_prompt(topic, "Beginner", "en", 10, [])
        assert "4-space indentation" in msgs[0]["content"]
        assert "never on a single line" in msgs[0]["content"]

    client.post("/login", data={"email": "student1@demo.test", "password": "learnloop123"})
    res_quiz = client.get("/quiz/1")
    assert res_quiz.status_code == 200
    assert b"renderQuizCodeBlocks" in res_quiz.data


def test_parameterized_svg_builders_and_ai_diagram_persistence(client):
    from data.grounded_svg_diagrams import (
        build_quiz_svg,
        render_mux_svg,
        render_series_parallel_svg,
        render_two_loop_mesh_svg,
        render_two_stage_gate_svg,
        render_voltage_divider_svg,
    )
    from quiz_generator import _build_prompt

    # 1. Verify all 5 parameterized SVG builders produce 420x200 SVGs with dynamic labels
    s1 = render_voltage_divider_svg("18V", "3Ω", "6Ω")
    s2 = render_series_parallel_svg("30V", "5Ω", "10Ω", "15Ω")
    s3 = render_two_loop_mesh_svg("24V", "12V", "4Ω", "8Ω", "2Ω")
    s4 = render_two_stage_gate_svg("NAND", "XOR", ["X", "Y", "Z"])
    s5 = render_mux_svg("8:1", ["S2", "S1", "S0"])
    for svg in (s1, s2, s3, s4, s5):
        assert 'viewBox="0 0 420 200"' in svg and svg.endswith("</svg>")
    assert "18V" in s1 and "3Ω" in s1 and "6Ω" in s1
    assert "30V" in s2 and "15Ω" in s2
    assert "24V" in s3 and "8Ω" in s3
    assert "NAND" in s4 and "XOR" in s4 and ">Z<" in s4
    assert "8:1" in s5 and "S2" in s5

    assert build_quiz_svg("voltage_divider", {"vin": "9V", "r1": "1kΩ", "r2": "2kΩ"}) is not None
    assert build_quiz_svg("unsupported_type", {}) is None

    # 2. Verify CSS .quiz-diagram-box rule exists
    res_css = client.get("/static/style.css")
    assert b".quiz-diagram-box" in res_css.data

    # 3. Verify AI prompt includes diagram_type/diagram_params for Circuit & Digital Electronics,
    #    and persisted AI questions store svg_diagram cleanly
    with app.app_context():
        user = User.query.filter_by(email="student1@demo.test").first()
        circuit_topic = Topic.query.filter_by(name="Series-Parallel Circuit Analysis").first()
        msgs = _build_prompt(circuit_topic, "Intermediate", "en", 10, [])
        assert "diagram_type" in msgs[0]["content"]
        assert "diagram_params" in msgs[0]["content"]

        mock_payload = {
            "questions": [
                {
                    "text": "Find Vout across R2 in the voltage divider with Vin = 15V, R1 = 5Ω, R2 = 10Ω.",
                    "option_a": "10 V",
                    "option_b": "5 V",
                    "option_c": "7.5 V",
                    "option_d": "12 V",
                    "correct_option": "A",
                    "difficulty": "medium",
                    "subtopic": "Voltage Divider",
                    "diagram_type": "voltage_divider",
                    "diagram_params": {"vin": "15V", "r1": "5Ω", "r2": "10Ω"},
                    "explanation": "Vout = 15 * 10 / (5 + 10) = 10 V.",
                }
            ]
        }

        with patch("quiz_generator.get_configured_api_key", return_value="gsk-mock-key"), \
             patch("quiz_generator._call_groq_json", return_value=mock_payload):
            qs = generate_band_linked_quiz(user.id, circuit_topic.id, "Intermediate", "en", count=1)

        assert len(qs) == 1
        assert qs[0].svg_diagram is not None
        assert "15V" in qs[0].svg_diagram and "10Ω" in qs[0].svg_diagram
