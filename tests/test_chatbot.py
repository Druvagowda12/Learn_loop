"""
Unit tests for Learnloop Multilingual Chatbot (chatbot.py)
"""

import pytest
from chatbot import answer_query, detect_script_language, FALLBACK_MESSAGES, format_api_error_message, load_env_file


def test_script_detection():
    # Latin script defaults to requested
    assert detect_script_language("How does the quiz work?", "en") == "en"
    # Devanagari script triggers Hindi
    assert detect_script_language("क्विज कैसे दें?", "en") == "hi"
    # Kannada script triggers Kannada
    assert detect_script_language("ಕ್ವಿಜ್ ಹೇಗೆ ತೆಗೆದುಕೊಳ್ಳುವುದು?", "en") == "kn"


def test_english_query_matched():
    res = answer_query("How does the quiz work?", requested_lang="en")
    assert res['matched'] is True
    assert res['lang'] == 'en'
    assert "Topics & Quizzes" in res['answer'] or "5" in res['answer']


def test_hindi_query_matched():
    res = answer_query("क्विज के बारे में बताएं", requested_lang="hi")
    assert res['matched'] is True
    assert res['lang'] == 'hi'
    assert "क्विज" in res['answer']


def test_kannada_query_matched():
    res = answer_query("ಕ್ವಿಜ್ ಬಗ್ಗೆ ಮಾಹಿತಿ", requested_lang="kn")
    assert res['matched'] is True
    assert res['lang'] == 'kn'
    assert "ಕ್ವಿಜ್" in res['answer']


def test_concept_pointer_query():
    res = answer_query("What is a pointer in C?", requested_lang="en")
    assert res['matched'] is True
    assert "address" in res['answer'].lower() or "memory" in res['answer'].lower()


def test_unmatched_query_triggers_fallback():
    res = answer_query("What is the stock price of Apple in 2026?", requested_lang="en")
    assert res['matched'] is False
    assert res['lang'] == 'en'
    assert "teacher" in res['answer'].lower() or "instructor" in res['answer'].lower()


def test_unmatched_hindi_fallback():
    res = answer_query("जापान की राजधानी क्या है?", requested_lang="hi")
    assert res['matched'] is False
    assert res['lang'] == 'hi'
    assert "शिक्षक" in res['answer']


def test_format_api_error_message():
    # 400 Invalid key
    msg_400 = format_api_error_message("HTTP 400: API_KEY_INVALID", provider="Google Gemini")
    assert "Invalid API Key" in msg_400
    assert "⚠️" in msg_400

    # 400 Invalid key JSON payload (checks error.message)
    msg_400_json_key = format_api_error_message(
        'HTTP 400 (gemini-3.5-flash-lite): {"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", "status": "INVALID_ARGUMENT"}}',
        provider="Google Gemini"
    )
    assert "Invalid API Key" in msg_400_json_key

    # 400 User location is not supported (region blocked, must NOT show Invalid API Key)
    msg_400_region = format_api_error_message(
        'HTTP 400 (gemini-3.5-flash-lite): {"error": {"code": 400, "message": "User location is not supported for the API use.", "status": "FAILED_PRECONDITION"}}',
        provider="Google Gemini"
    )
    assert "Invalid API Key" not in msg_400_region
    assert "hosting server region is blocked by Gemini" in msg_400_region

    # 400 Other error.message (must display error.message, NOT Invalid API Key)
    msg_400_other = format_api_error_message(
        'HTTP 400 (gemini-3.5-flash-lite): {"error": {"code": 400, "message": "Request payload size exceeds the limit.", "status": "INVALID_ARGUMENT"}}',
        provider="Google Gemini"
    )
    assert "Invalid API Key" not in msg_400_other
    assert "Request payload size exceeds the limit." in msg_400_other

    # 429 Quota
    msg_429 = format_api_error_message("HTTP 429: RESOURCE_EXHAUSTED", provider="Google Gemini")
    assert "Quota Limit Exceeded" in msg_429

    # 404 Deprecated / Not found
    msg_404 = format_api_error_message("HTTP 404: model no longer available", provider="Google Gemini")
    assert "Model Deprecated or Not Found" in msg_404


def test_api_error_returned_to_chat_ui(monkeypatch):
    monkeypatch.setattr('chatbot.call_gemini_api', lambda q, lang, key: (None, "HTTP 404: model deprecated"))
    monkeypatch.setattr('chatbot.get_configured_api_key', lambda passed_key: "test_key_abc")

    res = answer_query("Explain pointers", requested_lang="en")
    assert res['matched'] is False
    assert res['source'] == 'api_error'
    assert "⚠️" in res['answer']
    assert "Model Deprecated or Not Found" in res['answer']


def test_gemini_model_env_configuration(monkeypatch):
    """Verify GEMINI_MODEL env var defaults to gemini-3.5-flash-lite and respects overrides."""
    import io
    import json
    import urllib.request
    from chatbot import call_gemini_api, get_gemini_model

    # 1. Default / configured model check
    monkeypatch.delenv('GEMINI_MODEL', raising=False)
    assert get_gemini_model() == 'gemini-3.5-flash-lite'

    # 2. Custom override via GEMINI_MODEL env var
    monkeypatch.setenv('GEMINI_MODEL', 'gemini-custom-test-model')
    assert get_gemini_model() == 'gemini-custom-test-model'

    captured_urls = []

    class DummyResponse:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return json.dumps({
                'candidates': [{'content': {'parts': [{'text': 'Mocked AI answer'}]}}]
            }).encode('utf-8')

    def fake_urlopen(req, timeout=12):
        captured_urls.append(req.full_url)
        return DummyResponse()

    monkeypatch.setattr(urllib.request, 'urlopen', fake_urlopen)
    text, err = call_gemini_api("What is Ohm's law?", "en", "fake-key")
    assert err is None
    assert text == "Mocked AI answer"
    assert len(captured_urls) == 1
    assert "/models/gemini-custom-test-model:generateContent" in captured_urls[0]

