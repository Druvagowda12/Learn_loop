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
    # 401 Invalid key
    msg_401 = format_api_error_message("HTTP 401: invalid_api_key", provider="Groq")
    assert "Invalid API Key" in msg_401
    assert "GROQ_API_KEY" in msg_401
    assert "⚠️" in msg_401

    # 400 Invalid key JSON payload (checks error.message)
    msg_400_json_key = format_api_error_message(
        'HTTP 400 (llama-3.3-70b-versatile): {"error": {"code": "invalid_api_key", "message": "Invalid API Key"}}',
        provider="Groq"
    )
    assert "Invalid API Key" in msg_400_json_key

    # 400 User location is not supported (region blocked, must NOT show Invalid API Key)
    msg_400_region = format_api_error_message(
        'HTTP 400 (llama-3.3-70b-versatile): {"error": {"message": "User location is not supported for the API use.", "type": "invalid_request_error"}}',
        provider="Groq"
    )
    assert "Invalid API Key" not in msg_400_region
    assert "hosting server region is blocked by Groq" in msg_400_region

    # 400 Other error.message (must display error.message, NOT Invalid API Key)
    msg_400_other = format_api_error_message(
        'HTTP 400 (llama-3.3-70b-versatile): {"error": {"message": "Request payload size exceeds the limit.", "type": "invalid_request_error"}}',
        provider="Groq"
    )
    assert "Invalid API Key" not in msg_400_other
    assert "Request payload size exceeds the limit." in msg_400_other

    # 429 Quota / Rate limit
    msg_429 = format_api_error_message("HTTP 429: rate_limit_exceeded", provider="Groq")
    assert "Quota Limit Exceeded" in msg_429
    assert "Groq" in msg_429

    # 404 Deprecated / Not found
    msg_404 = format_api_error_message("HTTP 404: model_not_found", provider="Groq")
    assert "Model Deprecated or Not Found" in msg_404
    assert "GROQ_MODEL" in msg_404


def test_api_error_returned_to_chat_ui(monkeypatch):
    monkeypatch.setattr('chatbot.call_groq_api', lambda q, lang, key, history=None: (None, "HTTP 404: model_not_found"))
    monkeypatch.setattr('chatbot.get_configured_api_key', lambda passed_key: "gsk_test_key_abc")

    res = answer_query("Explain pointers", requested_lang="en")
    assert res['matched'] is False
    assert res['source'] == 'api_error'
    assert "⚠️" in res['answer']
    assert "Groq Error" in res['answer']
    assert "Model Deprecated or Not Found" in res['answer']


def test_groq_model_and_history_configuration(monkeypatch):
    """Verify GROQ_MODEL defaults to llama-3.3-70b-versatile, uses Groq OpenAI-compatible endpoint, and preserves system prompt, languages & history."""
    import json
    import urllib.request
    from chatbot import call_groq_api, get_groq_model

    # 1. Default model check
    monkeypatch.delenv('GROQ_MODEL', raising=False)
    assert get_groq_model() == 'llama-3.3-70b-versatile'

    # 2. Custom override via GROQ_MODEL env var
    monkeypatch.setenv('GROQ_MODEL', 'llama-3.3-70b-versatile')
    assert get_groq_model() == 'llama-3.3-70b-versatile'

    captured_requests = []

    class DummyResponse:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return json.dumps({
                'choices': [{'message': {'content': 'Mocked Groq answer'}}]
            }).encode('utf-8')

    def fake_urlopen(req, timeout=12):
        captured_requests.append({
            'url': req.full_url,
            'auth': req.get_header('Authorization'),
            'body': json.loads(req.data.decode('utf-8'))
        })
        return DummyResponse()

    monkeypatch.setattr(urllib.request, 'urlopen', fake_urlopen)

    history = [
        {'role': 'user', 'content': 'Hi'},
        {'role': 'assistant', 'content': 'Hello!'}
    ]
    text, err = call_groq_api("What is Ohm's law?", "kn", "gsk_fake_key", history=history)
    assert err is None
    assert text == "Mocked Groq answer"
    assert len(captured_requests) == 1

    req_info = captured_requests[0]
    assert req_info['url'] == "https://api.groq.com/openai/v1/chat/completions"
    assert req_info['auth'] == "Bearer gsk_fake_key"
    assert req_info['body']['model'] == "llama-3.3-70b-versatile"
    msgs = req_info['body']['messages']
    assert msgs[0]['role'] == 'system'
    assert 'Kannada' in msgs[0]['content']
    assert msgs[1] == {'role': 'user', 'content': 'Hi'}
    assert msgs[2] == {'role': 'assistant', 'content': 'Hello!'}
    assert msgs[3] == {'role': 'user', 'content': "What is Ohm's law?"}

