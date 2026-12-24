"""
Learnloop Flask Application
===========================
AI Adaptive Learning Framework for Engineering Students.
College Mini Project (VTU Belagavi, 2026-27).
"""

import os
import random
import json
import sys
import socket
import urllib.request
import html
import re
import uuid
from datetime import datetime, timezone, timedelta
from functools import wraps

# Campus/LAN DNS fallback resolver for Neon cloud connections
_orig_getaddrinfo = socket.getaddrinfo
def _safe_neon_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    try:
        return _orig_getaddrinfo(host, port, family, type, proto, flags)
    except socket.gaierror:
        if 'neon.tech' in host:
            try:
                url = f"https://dns.google/resolve?name={host}&type=A"
                req = urllib.request.urlopen(url, timeout=3)
                data = json.loads(req.read().decode())
                ips = [a['data'] for a in data.get('Answer', []) if a.get('type') == 1]
                if ips:
                    p = int(port or 5432)
                    return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (ip, p)) for ip in ips]
            except Exception:
                pass
        raise
socket.getaddrinfo = _safe_neon_getaddrinfo

from dotenv import load_dotenv
load_dotenv(override=True)  # Load variables from .env into os.environ with override

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify, abort, g,
    send_from_directory
)

from models import (
    db, User, Subject, Topic, Question,
    Attempt, AttemptAnswer, TopicProgress,
    Resource, ResourceView, ChatLog, utc_now,
    QuizAttempt, LessonProgress, Certificate, SeenQuestion,
    LearningInteraction, UserActivityLog
)

from engine import (
    compute_attempt_score, topic_mastery,
    next_difficulty, recommend, get_mastery_band, get_quiz_mastery_band,
    get_preferred_format
)

from chatbot import answer_query
from quiz_generator import generate_band_linked_quiz, clean_quiz_option_text
from seed import seed_database

from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

# Stable persistent secret key with environment override to prevent session loss on Render restarts
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'learnloop-prod-vtu-2026-secure-session-key-e47b19a'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# --- Database Configuration (Neon Cloud PostgreSQL / SQLite Fallback) ---
_raw_db_url = os.environ.get('DATABASE_URL', 'sqlite:///learnloop.db')

# Testing isolation: always use in-memory SQLite for test runs
if os.environ.get('TESTING') == '1':
    _db_url = 'sqlite:///:memory:'
else:
    # Normalize postgres:// to postgresql:// for SQLAlchemy 1.4+ compatibility
    if _raw_db_url.startswith('postgres://'):
        _db_url = _raw_db_url.replace('postgres://', 'postgresql://', 1)
    else:
        _db_url = _raw_db_url

app.config['SQLALCHEMY_DATABASE_URI'] = _db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Serverless PostgreSQL engine options:
# - pool_pre_ping: validates connections before use; cleanly handles idle/wake-up
# - pool_recycle: recycles connections after 5 minutes to prevent stale dropped sockets
# - connect_args.prepare_threshold=None: disables psycopg server-side prepared statements for PgBouncer
_engine_options = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}
if _db_url.startswith('postgresql') and '+psycopg2' not in _db_url:
    _engine_options['connect_args'] = {'prepare_threshold': None}
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = _engine_options

db.init_app(app)

# ---- Simple i18n implementation ----

def load_locale(lang):
    """Load translation JSON for the given language."""
    path = os.path.join(app.root_path, 'static', 'lang', f"{lang}.json")
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def get_current_lang():
    # 1. Cookie priority (set directly when user clicks language toggle)
    cookie_lang = request.cookies.get('learnloop_lang')
    if cookie_lang in ['en', 'hi', 'kn']:
        return cookie_lang
    # 2. Session priority
    sess_lang = session.get('preferred_language')
    if sess_lang in ['en', 'hi', 'kn']:
        return sess_lang
    # 3. User database priority if authenticated
    if 'user_id' in session:
        user = db.session.get(User, session['user_id'])
        if user and user.preferred_language in ['en', 'hi', 'kn']:
            return user.preferred_language
    return 'en'

def _(key):
    """Translate *key* using the current language.
    Falls back to the key itself if not found.
    """
    lang = get_current_lang()
    # Cache per request
    if not hasattr(g, 'translations') or g.get('lang') != lang:
        g.lang = lang
        g.translations = load_locale(lang)
    return g.translations.get(key, key)

SUBJECT_TRANSLATIONS = {
    'kn': {
        'C Programming': 'ಸಿ ಪ್ರೋಗ್ರಾಮಿಂಗ್',
        'Digital Electronics': 'ಡಿಜಿಟಲ್ ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್',
        'Engineering Mathematics': 'ಎಂಜಿನಿಯರಿಂಗ್ ಗಣಿತ',
        'Basic Electrical & Circuit Analysis': 'ಮೂಲ ವಿದ್ಯುತ್ ಮತ್ತು ಸರ್ಕ್ಯೂಟ್ ವಿಶ್ಲೇಷಣೆ'
    },
    'hi': {
        'C Programming': 'सी प्रोग्रामिंग',
        'Digital Electronics': 'डिजिटल इलेक्ट्रॉनिक्स',
        'Engineering Mathematics': 'इंजीनियरिंग गणित',
        'Basic Electrical & Circuit Analysis': 'बुनियादी इलेक्ट्रिकल और सर्किट विश्लेषण'
    }
}

TOPIC_TRANSLATIONS = {
    'kn': {
        'Arrays in C': 'ಸಿ ಯಲ್ಲಿ ಅರೇಗಳು (Arrays in C)',
        'Pointers and Memory': 'ಪಾಯಿಂಟರ್‌ಗಳು ಮತ್ತು ಮೆಮೊರಿ (Pointers & Memory)',
        'Functions and Recursion': 'ಫಂಕ್ಷನ್‌ಗಳು ಮತ್ತು ರಿಕರ್ಶನ್ (Functions & Recursion)',
        'Control Flow and Loops': 'ಕಂಟ್ರೋಲ್ ಫ್ಲೋ ಮತ್ತು ಲೂಪ್‌ಗಳು (Control Flow & Loops)',
        'Number Systems & Codes': 'ಸಂಖ್ಯಾ ಪದ್ಧತಿಗಳು & ಸಂಕೇತಗಳು',
        'Boolean Algebra & Logic Simplification': 'ಬೂಲಿಯನ್ ಬೀಜಗಣಿತ ಮತ್ತು ಲಾಜಿಕ್ ಸರಳೀಕರಣ',
        'Boolean Algebra & Logic': 'ಬೂಲಿಯನ್ ಬೀಜಗಣಿತ ಮತ್ತು ಲಾಜಿಕ್',
        'Logic Gates & Universal Realization': 'ಲಾಜಿಕ್ ಗೇಟ್‌ಗಳು ಮತ್ತು ಯುನಿವರ್ಸಲ್ ರಿಯಲೈಸೇಶನ್',
        'Combinational Logic Circuits': 'ಕಾಂಬಿನೇಶನಲ್ ಲಾಜಿಕ್ ಸರ್ಕ್ಯೂಟ್‌ಗಳು',
        'Matrices & Linear Systems': 'ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ಗಳು & ರೇಖೀಯ ವ್ಯವಸ್ಥೆಗಳು',
        'Differential Calculus': 'ಡಿಫರೆನ್ಷಿಯಲ್ ಕಲನಶಾಸ್ತ್ರ',
        'Integral Calculus': 'ಇಂಟಿಗ್ರಲ್ ಕಲನಶಾಸ್ತ್ರ',
        'Ohm\'s & Kirchhoff\'s Laws': 'ಓಮ್ಸ್ & ಕಿರ್ಚಾಫ್ಸ್ ನಿಯಮಗಳು',
        'Series-Parallel Circuit Analysis': 'ಸರಣಿ-ಸಮಾನಾಂತರ ಸರ್ಕ್ಯೂಟ್ ವಿಶ್ಲೇಷಣೆ',
        'Mesh & Nodal Analysis': 'ಮೆಶ್ & ನೋಡಲ್ ವಿಶ್ಲೇಷಣೆ'
    },
    'hi': {
        'Arrays in C': 'C में एरे (Arrays in C)',
        'Pointers and Memory': 'पॉइंटर्स और मेमोरी (Pointers & Memory)',
        'Functions and Recursion': 'फ़ंक्शन और रिकर्शन (Functions & Recursion)',
        'Control Flow and Loops': 'कंट्रोल फ्लो और लूप्स (Control Flow & Loops)',
        'Number Systems & Codes': 'संख्या प्रणाली और कोड',
        'Boolean Algebra & Logic Simplification': 'बूलियन बीजगणित और तर्क सरलीकरण',
        'Boolean Algebra & Logic': 'बूलियन बीजगणित और तर्क',
        'Logic Gates & Universal Realization': 'लॉजिक गेट्स और सार्वभौमिक अहसास',
        'Combinational Logic Circuits': 'संयोजन तर्क सर्किट',
        'Matrices & Linear Systems': 'मैट्रिसेस और रैखिक प्रणाली',
        'Differential Calculus': 'अवकलन गणित',
        'Integral Calculus': 'समाकलन गणित',
        'Ohm\'s & Kirchhoff\'s Laws': 'ओम और किरचॉफ के नियम',
        'Series-Parallel Circuit Analysis': 'श्रृंखला-समानांतर सर्किट विश्लेषण',
        'Mesh & Nodal Analysis': 'मेश और नोडल विश्लेषण'
    }
}

PATTERN_TRANSLATIONS = {
    'kn': {
        'Core Concept Summary: ': 'ಮೂಲ ಪರಿಕಲ್ಪನೆಯ ಸಾರಾಂಶ: ',
        'Video Lecture: ': 'ವಿಡಿಯೋ ಉಪನ್ಯಾಸ: ',
        'Step-by-Step Worked Problem: ': 'ಹಂತ-ಹಂತವಾಗಿ ಪರಿಹರಿಸಿದ ಸಮಸ್ಯೆ: ',
        'Challenge Practice Problem Set: ': 'ಸವಾಲಿನ ಅಭ್ಯಾಸ ಸಮಸ್ಯೆಗಳ ಸೆಟ್: ',
        ' Explained': ' ವಿವರಣೆ',
        'Concise engineering lecture notes covering fundamental principles, key definitions, and VTU exam highlights for ': 'ಮೂಲ ತತ್ವಗಳು, ಪ್ರಮುಖ ವ್ಯಾಖ್ಯಾನಗಳು ಮತ್ತು ವಿಟಿಯು ಪರೀಕ್ಷಾ ಮುಖ್ಯಾಂಶಗಳನ್ನು ಒಳಗೊಂಡ ಸಂಕ್ಷಿಪ್ತ ಎಂಜಿನಿಯರಿಂಗ್ ಉಪನ್ಯಾಸ ಟಿಪ್ಪಣಿಗಳು: ',
        'Curated engineering video lecture and step-by-step visual demonstration for ': 'ಆಯ್ದ ಎಂಜಿನಿಯರಿಂಗ್ ವಿಡಿಯೋ ಉಪನ್ಯಾಸ ಮತ್ತು ಹಂತ-ಹಂತದ ಪ್ರಾತ್ಯಕ್ಷಿಕೆ: ',
        'Fully worked VTU-standard numerical/code example demonstrating application of ': 'ಅನ್ವಯಿಕತೆಯನ್ನು ಪ್ರದರ್ಶಿಸುವ ಸಂಪೂರ್ಣವಾಗಿ ಪರಿಹರಿಸಿದ ವಿಟಿಯು ಗುಣಮಟ್ಟದ ಸಂಖ್ಯಾತ್ಮಕ/ಕೋಡ್ ಉದಾಹರಣೆ: ',
        'Higher-order thinking questions and exam-style problem scenarios for ': 'ಉನ್ನತ ಮಟ್ಟದ ಚಿಂತನೆಯ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಪರೀಕ್ಷಾ ಶೈಲಿಯ ಸಮಸ್ಯೆ ಸನ್ನಿವೇಶಗಳು: ',
        'notes': 'ಟಿಪ್ಪಣಿಗಳು',
        'video': 'ವಿಡಿಯೋ',
        'example': 'ಉದಾಹರಣೆ',
        'practice': 'ಅಭ್ಯಾಸ',
        'easy': 'ಸುಲಭ',
        'Easy': 'ಸುಲಭ',
        'medium': 'ಮಧ್ಯಮ',
        'Medium': 'ಮಧ್ಯಮ',
        'hard': 'ಕಠಿಣ',
        'Hard': 'ಕಠಿಣ',
        'Needs Attention': 'ಗಮನ ಹರಿಸಬೇಕಾಗಿದೆ',
        'On Track': 'ಉತ್ತಮ ಪ್ರಗತಿಯಲ್ಲಿದೆ',
        'No attempts': 'ಯಾವುದೇ ಪ್ರಯತ್ನಗಳಿಲ್ಲ',
        'Class Avg': 'ತರಗತಿ ಸರಾಸರಿ',
        'Low Mastery': 'ಕಡಿಮೆ ಪರಿಣತಿ',
        'Inspect Materials →': 'ಸಾಮಗ್ರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ →',
        'student(s)': 'ವಿದ್ಯಾರ್ಥಿ(ಗಳು)',
        'total attempts': 'ಒಟ್ಟು ಪ್ರಯತ್ನಗಳು'
    },
    'hi': {
        'Core Concept Summary: ': 'मूल अवधारणा सारांश: ',
        'Video Lecture: ': 'वीडियो व्याख्यान: ',
        'Step-by-Step Worked Problem: ': 'चरण-दर-चरण हल की गई समस्या: ',
        'Challenge Practice Problem Set: ': 'चुनौती अभ्यास समस्या सेट: ',
        ' Explained': ' की व्याख्या',
        'Concise engineering lecture notes covering fundamental principles, key definitions, and VTU exam highlights for ': 'मूल सिद्धांतों, प्रमुख परिभाषाओं और VTU परीक्षा के मुख्य अंशों को शामिल करते संक्षिप्त इंजीनियरिंग व्याख्यान नोट्स: ',
        'Curated engineering video lecture and step-by-step visual demonstration for ': 'चयनित इंजीनियरिंग वीडियो व्याख्यान और चरण-दर-चरण दृश्य प्रदर्शन: ',
        'Fully worked VTU-standard numerical/code example demonstrating application of ': 'उपयोग प्रदर्शित करने वाला पूर्णतः हल किया गया VTU-मानक संख्यात्मक/कोड उदाहरण: ',
        'Higher-order thinking questions and exam-style problem scenarios for ': 'उच्च-स्तरीय विचारणीय प्रश्न और परीक्षा-शैली परिदृश्य: ',
        'notes': 'नोट्स',
        'video': 'वीडियो',
        'example': 'उदाहरण',
        'practice': 'अभ्यास',
        'easy': 'सरल',
        'Easy': 'सरल',
        'medium': 'मध्यम',
        'Medium': 'मध्यम',
        'hard': 'कठिन',
        'Hard': 'कठिन',
        'Needs Attention': 'ध्यान देने की आवश्यकता',
        'On Track': 'सही रास्ते पर',
        'No attempts': 'कोई प्रयास नहीं',
        'Class Avg': 'कक्षा औसत',
        'Low Mastery': 'कम दक्षता',
        'Inspect Materials →': 'अध्ययन सामग्री देखें →',
        'student(s)': 'छात्र',
        'total attempts': 'कुल प्रयास'
    }
}

def localize_text(text):
    if not text:
        return text
    lang = get_current_lang()
    if lang == 'en':
        return text
    
    # 1. Direct dictionary match
    loc = load_locale(lang)
    if text in loc:
        return loc[text]
    
    # 2. Subject match
    sub_map = SUBJECT_TRANSLATIONS.get(lang, {})
    if text in sub_map:
        return sub_map[text]
    
    # 3. Topic match
    top_map = TOPIC_TRANSLATIONS.get(lang, {})
    if text in top_map:
        return top_map[text]
    
    # 4. Pattern matches (Titles & Descriptions)
    patterns = PATTERN_TRANSLATIONS.get(lang, {})
    if text in patterns:
        return patterns[text]
    
    for prefix, trans_prefix in patterns.items():
        if text.startswith(prefix):
            remainder = text[len(prefix):]
            suffix = ' Explained'
            if remainder.endswith(suffix):
                topic_part = remainder[:-len(suffix)]
                translated_topic = top_map.get(topic_part, topic_part)
                trans_suffix = patterns.get(suffix, suffix)
                return f"{trans_prefix}{translated_topic}{trans_suffix}"
            
            dot_suffix = '.'
            has_dot = remainder.endswith(dot_suffix)
            topic_part = remainder[:-1] if has_dot else remainder
            translated_topic = top_map.get(topic_part, topic_part)
            return f"{trans_prefix}{translated_topic}{'.' if has_dot else ''}"

    return text


def render_notes_markdown(text):
    """Renders structured Markdown notes with syntax-highlighted code blocks, copy buttons, formula boxes, collapsible solutions, and checklists."""
    if not text:
        return ""

    # 0. Protect & recursively render collapsible :::solution[Show | Hide] ... ::: blocks
    solution_blocks = []

    def repl_solution(match):
        raw_label = (match.group(1) or "").strip()
        inner_md = (match.group(2) or "").strip()
        if "|" in raw_label:
            show_lbl, hide_lbl = [part.strip() for part in raw_label.split("|", 1)]
        elif raw_label:
            show_lbl = raw_label
            hide_lbl = "Hide Solution"
        else:
            show_lbl = "Show Step-by-Step Solution"
            hide_lbl = "Hide Solution"

        inner_html = render_notes_markdown(inner_md)
        details_html = (
            f'<details class="solution-toggle group my-4 rounded-2xl border border-[#d8cebe] bg-[#fbf8f1] shadow-xs overflow-hidden max-w-full">'
            f'  <summary class="flex items-center justify-between gap-3 px-4 py-3 cursor-pointer select-none bg-[#ede6da]/80 hover:bg-[#ede6da] text-[#10222c] border-l-4 border-[#1a6b5f] font-bold text-xs sm:text-sm transition-colors list-none">'
            f'    <span class="flex items-center gap-2.5 min-w-0">'
            f'      <span class="w-6 h-6 rounded-lg bg-[#1a6b5f] text-[#e8a33d] flex items-center justify-center text-xs font-extrabold shrink-0">★</span>'
            f'      <span class="solution-label-closed group-open:hidden truncate">{html.escape(show_lbl)}</span>'
            f'      <span class="solution-label-open hidden group-open:inline text-[#1a6b5f] truncate">{html.escape(hide_lbl)}</span>'
            f'    </span>'
            f'    <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-[#10222c] text-[#e8a33d] text-[11px] font-bold shrink-0">'
            f'      <span class="solution-chevron-closed group-open:hidden">▼</span>'
            f'      <span class="solution-chevron-open hidden group-open:inline">▲</span>'
            f'    </span>'
            f'  </summary>'
            f'  <div class="solution-body p-4 sm:p-5 border-t border-[#e2dacd] bg-white/90 space-y-3 overflow-x-auto max-w-full">'
            f'    {inner_html}'
            f'  </div>'
            f'</details>'
        )
        solution_blocks.append(details_html)
        return f"\n\n<!--SOLUTION_BLOCK_{len(solution_blocks)-1}-->\n\n"

    text = re.sub(
        r':::solution(?:\[(.*?)\])?\r?\n([\s\S]*?)\r?\n:::',
        repl_solution,
        text
    )

    # 1. Protect code blocks ```lang ... ``` and inline <svg>...</svg> diagrams
    svg_blocks = []

    def repl_svg(match):
        svg_html = match.group(0).strip()
        card_html = (
            f'<div class="svg-figure-card my-4 shadow-xs flex justify-center overflow-x-auto" '
            f'style="background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; max-width: 100%;">'
            f'{svg_html}'
            f'</div>'
        )
        svg_blocks.append(card_html)
        return f"\n\n<!--SVG_BLOCK_{len(svg_blocks)-1}-->\n\n"

    text = re.sub(r'<svg\b[^>]*>[\s\S]*?</svg>', repl_svg, text)

    code_blocks = []
    pattern = r'```([a-zA-Z0-9_-]*)\n?([\s\S]*?)```'

    def repl_code(match):
        lang = match.group(1) or 'code'
        code_content = match.group(2).strip()
        escaped_code = html.escape(code_content)
        block_html = (
            f'<div class="code-block-wrapper my-5 rounded-2xl overflow-hidden border border-[#213947] bg-[#10222c] shadow-lg">'
            f'  <div class="flex items-center justify-between px-4 py-2.5 bg-[#0c1b23] border-b border-[#1b303d] text-xs">'
            f'    <div class="flex items-center gap-2">'
            f'      <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>'
            f'      <span class="font-mono text-emerald-300 font-bold uppercase tracking-wider text-[11px]">{lang}</span>'
            f'    </div>'
            f'    <button type="button" onclick="copyCode(this)" class="copy-code-btn flex items-center gap-1.5 text-[11px] text-gray-300 hover:text-white transition px-2.5 py-1 rounded-lg bg-white/10 hover:bg-white/20 font-sans font-semibold">'
            f'      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3"/></svg>'
            f'      <span>Copy</span>'
            f'    </button>'
            f'  </div>'
            f'  <pre class="p-4 sm:p-5 text-emerald-300 font-mono text-xs sm:text-[13px] leading-relaxed overflow-x-auto whitespace-pre"><code>{escaped_code}</code></pre>'
            f'</div>'
        )
        code_blocks.append(block_html)
        return f"<!--CODE_BLOCK_{len(code_blocks)-1}-->"

    text = re.sub(pattern, repl_code, text)

    # 1.5 Normalize \(...\) / \[...\] and protect Math ($$...$$ and $...$) for KaTeX auto-render
    text = re.sub(r'\\\[([\s\S]*?)\\\]', r'$$\1$$', text)
    text = re.sub(r'\\\(([^\n]*?)\\\)', r'$\1$', text)

    math_blocks = []

    def repl_math_block(match):
        expr = html.escape(match.group(1).strip())
        card_html = (
            f'<div class="katex-display-card my-4 p-4 bg-amber-50/80 border-l-4 border-[#e8a33d] '
            f'rounded-r-2xl text-xs sm:text-sm text-[#10222c] overflow-x-auto shadow-xs leading-relaxed">'
            f'$$\n{expr}\n$$</div>'
        )
        math_blocks.append(card_html)
        return f"\n\n<!--MATH_BLOCK_{len(math_blocks)-1}-->\n\n"

    text = re.sub(r'\$\$([\s\S]*?)\$\$', repl_math_block, text)

    math_inlines = []

    def repl_math_inline(match):
        expr = html.escape(match.group(1).strip())
        span_html = f'<span class="katex-inline text-[#10222c] px-0.5">${expr}$</span>'
        math_inlines.append(span_html)
        return f"<!--MATH_INLINE_{len(math_inlines)-1}-->"

    text = re.sub(r'(?<!\\)\$([^\$\n]+?)(?<!\\)\$', repl_math_inline, text)

    # 1.6 Protect inline code `...` before table/bold parsing so symbols like * or | stay untouched
    inline_codes = []

    def repl_inline_code(match):
        code_html = (
            f'<code class="px-1.5 py-0.5 rounded font-mono text-xs bg-[#ede6da] '
            f'text-[#10222c] font-semibold border border-[#dcd3c4]">{html.escape(match.group(1))}</code>'
        )
        inline_codes.append(code_html)
        return f"<!--INLINE_CODE_{len(inline_codes)-1}-->"

    text = re.sub(r'`([^`\n]+)`', repl_inline_code, text)

    # 2. Markdown Tables
    lines = text.split('\n')
    out_lines = []
    in_table = False
    table_lines = []

    def flush_table(tbl):
        if not tbl:
            return ""
        rows = []
        for l in tbl:
            if re.match(r'^\s*\|?\s*:?-+:?\s*\|', l):
                continue
            cols = [c.strip() for c in l.strip('|').split('|')]
            rows.append(cols)
        if not rows:
            return ""
        res = '<div class="overflow-x-auto my-5 shadow-sm rounded-xl border border-[#e2dacd]"><table class="min-w-full text-xs text-left">'
        res += '<thead class="bg-[#ede6da] text-[#10222c] font-bold"><tr>'
        for col in rows[0]:
            res += f'<th class="px-4 py-3 border-b border-[#e2dacd]">{col}</th>'
        res += '</tr></thead><tbody class="divide-y divide-[#ede6da] bg-white">'
        for row in rows[1:]:
            res += '<tr class="hover:bg-[#fffdf8] transition-colors">'
            for cell in row:
                res += f'<td class="px-4 py-2.5">{cell}</td>'
            res += '</tr>'
        res += '</tbody></table></div>'
        return res

    for line in lines:
        if line.strip().startswith('|') and '|' in line.strip()[1:]:
            table_lines.append(line)
            in_table = True
        else:
            if in_table:
                out_lines.append(flush_table(table_lines))
                table_lines = []
                in_table = False
            out_lines.append(line)
    if in_table:
        out_lines.append(flush_table(table_lines))

    text = '\n'.join(out_lines)

    # 3. Numbered Section Headers (## 1., ## 2., ## 3., ## 4.)
    text = re.sub(
        r'^##\s+1\.\s+(.*)$',
        r'<div class="pt-6 pb-2"><h2 class="text-lg sm:text-xl font-serif font-bold text-[#10222c] flex items-center gap-2.5 border-b-2 border-[#1a6b5f] pb-2.5"><span class="w-7 h-7 rounded-lg bg-[#1a6b5f] text-white flex items-center justify-center text-xs font-sans font-bold shadow-xs">1</span><span>\1</span></h2></div>',
        text, flags=re.MULTILINE
    )
    text = re.sub(
        r'^##\s+2\.\s+(.*)$',
        r'<div class="pt-6 pb-2"><h2 class="text-lg sm:text-xl font-serif font-bold text-[#10222c] flex items-center gap-2.5 border-b-2 border-[#e8a33d] pb-2.5"><span class="w-7 h-7 rounded-lg bg-[#e8a33d] text-[#10222c] flex items-center justify-center text-xs font-sans font-bold shadow-xs">2</span><span>\1</span></h2></div>',
        text, flags=re.MULTILINE
    )
    text = re.sub(
        r'^##\s+3\.\s+(.*)$',
        r'<div class="pt-6 pb-2"><h2 class="text-lg sm:text-xl font-serif font-bold text-[#10222c] flex items-center gap-2.5 border-b-2 border-blue-600 pb-2.5"><span class="w-7 h-7 rounded-lg bg-blue-600 text-white flex items-center justify-center text-xs font-sans font-bold shadow-xs">3</span><span>\1</span></h2></div>',
        text, flags=re.MULTILINE
    )
    text = re.sub(
        r'^##\s+4\.\s+(.*)$',
        r'<div class="pt-6 pb-2"><h2 class="text-lg sm:text-xl font-serif font-bold text-[#10222c] flex items-center gap-2.5 border-b-2 border-emerald-600 pb-2.5"><span class="w-7 h-7 rounded-lg bg-emerald-600 text-white flex items-center justify-center text-xs font-sans font-bold shadow-xs">4</span><span>\1</span></h2></div>',
        text, flags=re.MULTILINE
    )

    # 4. General Subheadings (###, ##, and top-level # -> clean styled headings without raw #)
    text = re.sub(r'^###\s+(.*)$', r'<h3 class="text-sm sm:text-base font-bold text-[#10222c] mt-5 mb-2 flex items-center gap-1.5"><span class="text-amber-600">▸</span> \1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^##\s+(.*)$', r'<h2 class="text-base sm:text-lg font-bold text-[#10222c] mt-6 mb-2 border-b border-[#ede6da] pb-1">\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^#\s+(.*)$', r'<h3 class="text-lg sm:text-xl font-serif font-bold text-[#10222c] mt-1 mb-4 pb-2 border-b-2 border-[#e8a33d]/60">\1</h3>', text, flags=re.MULTILINE)

    # 5. Checkpoints: - [x] ...
    text = re.sub(
        r'^\s*[•\-\*]\s+\[x\]\s+(.*)$',
        r'<div class="flex items-start gap-3 my-2 p-3 rounded-xl bg-emerald-50/80 border border-emerald-200 text-xs sm:text-sm text-gray-800 shadow-2xs"><span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center text-[10px] font-bold shrink-0 mt-0.5">✓</span><div class="leading-relaxed">\1</div></div>',
        text, flags=re.MULTILINE
    )

    # 6. Blockquotes (> ...) & Horizontal dividers (---)
    text = re.sub(
        r'^>\s+(.*)$',
        r'<blockquote class="p-3.5 my-3.5 bg-[#ede6da]/60 border-l-4 border-[#1a6b5f] text-xs sm:text-sm text-gray-700 rounded-r-xl italic leading-relaxed">\1</blockquote>',
        text, flags=re.MULTILINE
    )
    text = re.sub(r'^---$', r'<hr class="my-6 border-[#e2dacd]">', text, flags=re.MULTILINE)

    # 7. Bold (**...**) & split any inline dash sub-lists onto dedicated lines
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong class="font-bold text-[#10222c]">\1</strong>', text)
    text = re.sub(r'([:;])[ \t]+-[ \t]+(?=<strong)', r'\1\n- ', text)
    text = re.sub(r'(?<=[^\n])[ \t]+-[ \t]+(?=<strong[^>]*>[^<]+:</strong>)', r'\n- ', text)

    # Isolate standalone block placeholders on their own lines
    text = re.sub(r'(<!--(?:CODE|SVG|SOLUTION|MATH)_BLOCK_\d+-->)', r'\n\1\n', text)

    # 8. Block & Nested List State-Machine Parser (handles bullets, indented sub-bullets, numbered lists, paragraphs)
    out_blocks = []
    para_lines = []
    ul_items = []
    sub_ul_items = []
    ol_items = []
    ol_start = 1

    def flush_sub_ul():
        nonlocal sub_ul_items
        if not sub_ul_items:
            return
        sub_html = '<ul class="mt-1.5 ml-5 list-[circle] space-y-1.5 text-xs sm:text-sm text-gray-700 leading-relaxed">' + ''.join(sub_ul_items) + '</ul>'
        sub_ul_items = []
        if ul_items:
            ul_items[-1] = ul_items[-1][:-5] + sub_html + '</li>'
        elif ol_items:
            ol_items[-1] = ol_items[-1][:-5] + sub_html + '</li>'
        else:
            out_blocks.append(sub_html)

    def flush_lists():
        nonlocal ul_items, ol_items
        flush_sub_ul()
        if ul_items:
            out_blocks.append('<ul class="my-2.5 ml-5 list-disc space-y-1.5 text-xs sm:text-sm text-gray-700 leading-relaxed">' + ''.join(ul_items) + '</ul>')
            ul_items = []
        if ol_items:
            start_attr = f' start="{ol_start}"' if ol_start != 1 else ''
            out_blocks.append(f'<ol{start_attr} class="my-2.5 ml-5 list-decimal space-y-2 text-xs sm:text-sm text-gray-700 leading-relaxed">' + ''.join(ol_items) + '</ol>')
            ol_items = []

    def flush_para():
        nonlocal para_lines
        if para_lines:
            joined = '<br>'.join(para_lines)
            out_blocks.append(f'<p class="text-xs sm:text-sm text-gray-700 leading-relaxed my-2.5">{joined}</p>')
            para_lines = []

    block_prefixes = ('<div', '<table', '<h', '<details', '<blockquote', '<hr', '<!--CODE_BLOCK_', '<!--SVG_BLOCK_', '<!--SOLUTION_BLOCK_', '<!--MATH_BLOCK_')

    for raw_line in text.split('\n'):
        stripped = raw_line.strip()
        if not stripped:
            flush_para()
            flush_lists()
            continue

        if stripped.startswith(block_prefixes):
            flush_para()
            flush_lists()
            out_blocks.append(stripped)
            continue

        bullet_m = re.match(r'^(\s*)[•\-\*]\s+(.*)$', raw_line)
        if bullet_m:
            flush_para()
            indent = len(bullet_m.group(1))
            item_text = bullet_m.group(2).strip()
            li_html = f'<li class="leading-relaxed">{item_text}</li>'
            if indent >= 2 and (ul_items or ol_items):
                sub_ul_items.append(li_html)
            else:
                flush_sub_ul()
                if ol_items:
                    flush_lists()
                ul_items.append(li_html)
            continue

        num_m = re.match(r'^(\s*)(\d+)\.\s+(.*)$', raw_line)
        if num_m:
            flush_para()
            flush_sub_ul()
            if ul_items:
                flush_lists()
            if not ol_items:
                ol_start = int(num_m.group(2))
            ol_items.append(f'<li class="leading-relaxed">{num_m.group(3).strip()}</li>')
            continue

        flush_lists()
        para_lines.append(stripped)

    flush_para()
    flush_lists()

    result = '\n'.join(out_blocks)

    # 9. Restore inline code, KaTeX formulas, fenced code blocks, SVG diagrams, and collapsible solution cards
    for i, ic in enumerate(inline_codes):
        result = result.replace(f"<!--INLINE_CODE_{i}-->", ic)
    for i, mi in enumerate(math_inlines):
        result = result.replace(f"<!--MATH_INLINE_{i}-->", mi)
    for i, mb in enumerate(math_blocks):
        result = result.replace(f"<!--MATH_BLOCK_{i}-->", mb)
    for i, cb in enumerate(code_blocks):
        result = result.replace(f"<!--CODE_BLOCK_{i}-->", cb)
    for i, sb in enumerate(svg_blocks):
        result = result.replace(f"<!--SVG_BLOCK_{i}-->", sb)
    for i, solb in enumerate(solution_blocks):
        result = result.replace(f"<!--SOLUTION_BLOCK_{i}-->", solb)

    return result

# expose _ and localize to Jinja templates
app.jinja_env.globals['_'] = _
app.jinja_env.filters['localize'] = localize_text
app.jinja_env.globals['localize'] = localize_text
app.jinja_env.filters['render_notes'] = render_notes_markdown
app.jinja_env.globals['render_notes'] = render_notes_markdown

@app.route('/set_language/<lang>')
def set_language(lang):
    if lang not in ['en', 'hi', 'kn']:
        lang = 'en'
    session['preferred_language'] = lang
    if 'user_id' in session:
        user = db.session.get(User, session['user_id'])
        if user:
            user.preferred_language = lang
            db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.args.get('format') == 'json':
        resp = jsonify({'status': 'ok', 'lang': lang})
    else:
        flash(f'Language switched to {lang.upper()}.', 'success')
        resp = redirect(request.referrer or url_for('index'))
    resp.set_cookie('learnloop_lang', lang, max_age=30*86400, path='/', samesite='Lax')
    return resp

@app.before_request
def protect_faculty_routes():
    if request.path.startswith('/faculty'):
        user_id = session.get('user_id')
        role = str(session.get('role', '')).strip().lower()
        if user_id and not role:
            u = db.session.get(User, user_id)
            if u:
                role = str(u.role).strip().lower()
                session['role'] = role
        if not user_id or role not in ('faculty', 'teacher'):
            abort(403)

@app.after_request
def set_language_cookie(response):
    lang = get_current_lang()
    if request.cookies.get('learnloop_lang') != lang:
        response.set_cookie('learnloop_lang', lang, max_age=30*86400, path='/', samesite='Lax')
    return response

@app.route('/api/translations/<lang>')
def api_translations(lang):
    if lang not in ['en', 'hi', 'kn']:
        lang = 'en'
    return jsonify(load_locale(lang))

# ---- End of i18n ----

# Ensure database tables and initial seed data exist
with app.app_context():
    try:
        db.create_all()
        from sqlalchemy import inspect as sa_inspect, text as sa_text
        q_cols = [c['name'] for c in sa_inspect(db.engine).get_columns('questions')]
        if 'diagram_svg' not in q_cols:
            if db.engine.dialect.name == 'postgresql':
                db.session.execute(sa_text("ALTER TABLE questions ADD COLUMN IF NOT EXISTS diagram_svg TEXT;"))
            else:
                db.session.execute(sa_text("ALTER TABLE questions ADD COLUMN diagram_svg TEXT;"))
            db.session.commit()

        # Preserve existing Supabase/Postgres users: add cohort columns only when missing.
        user_cols = [c['name'] for c in sa_inspect(db.engine).get_columns('users')]
        if db.engine.dialect.name == 'postgresql':
            db.session.execute(sa_text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS study_year VARCHAR(20) DEFAULT '1st Year';"
            ))
            db.session.execute(sa_text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS semester VARCHAR(20) DEFAULT '1st Sem';"
            ))
        else:
            if 'study_year' not in user_cols:
                db.session.execute(sa_text(
                    "ALTER TABLE users ADD COLUMN study_year VARCHAR(20) DEFAULT '1st Year';"
                ))
            if 'semester' not in user_cols:
                db.session.execute(sa_text(
                    "ALTER TABLE users ADD COLUMN semester VARCHAR(20) DEFAULT '1st Sem';"
                ))
        db.session.execute(sa_text(
            "UPDATE users SET study_year = '1st Year' WHERE study_year IS NULL;"
        ))
        db.session.execute(sa_text(
            "UPDATE users SET semester = '1st Sem' WHERE semester IS NULL;"
        ))

        # Ensure adaptive timer, certificate, and activity columns exist
        att_cols = [c['name'] for c in sa_inspect(db.engine).get_columns('attempts')]
        qa_cols = [c['name'] for c in sa_inspect(db.engine).get_columns('quiz_attempts')]
        cert_cols = [c['name'] for c in sa_inspect(db.engine).get_columns('certificates')]
        if db.engine.dialect.name == 'postgresql':
            db.session.execute(sa_text("ALTER TABLE attempts ADD COLUMN IF NOT EXISTS time_taken_seconds INTEGER;"))
            db.session.execute(sa_text("ALTER TABLE quiz_attempts ADD COLUMN IF NOT EXISTS time_taken_seconds INTEGER;"))
            db.session.execute(sa_text("ALTER TABLE certificates ALTER COLUMN course_id DROP NOT NULL;"))
            db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN IF NOT EXISTS subject_id INTEGER REFERENCES subjects(id) ON DELETE SET NULL;"))
            db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN IF NOT EXISTS subject_name VARCHAR(150);"))
            db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN IF NOT EXISTS certificate_id VARCHAR(64);"))
            db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN IF NOT EXISTS issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP;"))
        else:
            if 'time_taken_seconds' not in att_cols:
                db.session.execute(sa_text("ALTER TABLE attempts ADD COLUMN time_taken_seconds INTEGER;"))
            if 'time_taken_seconds' not in qa_cols:
                db.session.execute(sa_text("ALTER TABLE quiz_attempts ADD COLUMN time_taken_seconds INTEGER;"))
            if 'subject_id' not in cert_cols:
                db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN subject_id INTEGER;"))
            if 'subject_name' not in cert_cols:
                db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN subject_name VARCHAR(150);"))
            if 'certificate_id' not in cert_cols:
                db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN certificate_id VARCHAR(64);"))
            if 'issue_date' not in cert_cols:
                db.session.execute(sa_text("ALTER TABLE certificates ADD COLUMN issue_date TIMESTAMP;"))

        db.session.commit()
        if not Subject.query.first():
            seed_database(app)
    except Exception as e:
        print(f"Database initialization notice: {e}", file=sys.stderr)

# -----------------------------------------------------------------------------
# Auth Helpers & Decorators
# -----------------------------------------------------------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please sign in to access this feature.", "warning")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def faculty_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            flash("Please sign in with a faculty account to access the teacher view.", "warning")
            return redirect(url_for('login', next=request.url))
        role = str(session.get('role', '')).strip().lower()
        if not role:
            u = db.session.get(User, user_id)
            if u:
                role = str(u.role).strip().lower()
                session['role'] = role
        if role not in ('faculty', 'teacher'):
            flash("Access restricted. The Teacher Oversight Portal is only accessible to verified faculty accounts.", "error")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

teacher_required = faculty_required


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            flash("Please sign in with an admin or faculty account.", "warning")
            return redirect(url_for('login', next=request.url))
        role = str(session.get('role', '')).strip().lower()
        if not role:
            u = db.session.get(User, user_id)
            if u:
                role = str(u.role).strip().lower()
                session['role'] = role
        if role not in ('admin', 'faculty', 'teacher'):
            flash("Access restricted. Admin privileges required.", "error")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function


NAME_REGEX = re.compile(r'^[A-Za-z\s]{2,50}$')
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
SPECIAL_CHAR_REGEX = re.compile(r'[!@#$%^&*(),.?":{}|<>]')


def validate_registration_input(name: str, email: str, password: str, confirm_password: str):
    """Validates registration inputs against strict full name, email, and strong password rules."""
    if not NAME_REGEX.fullmatch(name):
        return "Full Name must be 2–50 characters and contain letters and spaces only (no numbers or symbols)."
    if not EMAIL_REGEX.fullmatch(email):
        return "Please enter a valid email address (e.g., student@college.edu)."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r'[A-Za-z]', password):
        return "Password must include at least one letter (A–Z or a–z)."
    if not re.search(r'[0-9]', password):
        return "Password must include at least one number (0–9)."
    if not SPECIAL_CHAR_REGEX.search(password):
        return "Password must include at least one special character (!@#$%^&*(),.?\":{}|<>)."
    if password != confirm_password:
        return "Password and Confirm Password do not match."
    return None


def log_user_activity(user_id, action_type, subject=None, topic=None, duration_seconds=0):
    """Safely logs user activity into user_activity_logs without interrupting primary flows."""
    if not user_id:
        return
    try:
        entry = UserActivityLog(
            user_id=user_id,
            action_type=action_type,
            subject=subject[:120] if subject else None,
            topic=topic[:150] if topic else None,
            duration_seconds=max(0, int(duration_seconds or 0)),
            timestamp=utc_now(),
        )
        db.session.add(entry)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        print(f"[Activity Log Notice] {exc}", file=sys.stderr)


def check_and_award_certificates(user_id, target_subject_id=None):
    """Awards a subject completion certificate once all topics in a single subject reach Mastered (>=80%)."""
    awarded = []
    progress_rows = TopicProgress.query.filter_by(user_id=user_id).all()
    if not progress_rows:
        return awarded

    progress_by_topic = {p.topic_id: p for p in progress_rows}
    if target_subject_id is not None:
        subject_ids_to_check = [target_subject_id]
    else:
        subject_ids_to_check = sorted({
            p.topic.subject_id for p in progress_rows if p.topic and p.topic.subject_id
        })

    for sub_id in subject_ids_to_check:
        sub = db.session.get(Subject, sub_id)
        if not sub or not sub.topics:
            continue
        all_mastered = all(
            (t.id in progress_by_topic and float(progress_by_topic[t.id].mastery_pct or 0.0) >= 80.0)
            for t in sub.topics
        )
        if not all_mastered:
            continue

        existing = Certificate.query.filter(
            Certificate.user_id == user_id,
            db.or_(
                Certificate.subject_id == sub.id,
                Certificate.subject_name == sub.name,
            )
        ).first()
        if existing:
            continue

        cert_code = f"LL-CERT-{utc_now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        cert = Certificate(
            user_id=user_id,
            course_id=None,
            subject_id=sub.id,
            subject_name=sub.name,
            certificate_id=cert_code,
            cert_uuid=str(uuid.uuid4()),
            issued_at=utc_now(),
            issue_date=utc_now(),
        )
        db.session.add(cert)
        db.session.commit()
        awarded.append(cert)
        log_user_activity(user_id, 'certificate_earned', subject=sub.name, topic='Subject Mastery')

    return awarded

VALID_STUDY_YEARS = ('1st Year', '2nd Year', '3rd Year', '4th Year')
VALID_SEMESTERS = (
    '1st Sem', '2nd Sem', '3rd Sem', '4th Sem',
    '5th Sem', '6th Sem', '7th Sem', '8th Sem',
)
SEMESTER_TO_YEAR = {
    '1st Sem': '1st Year',
    '2nd Sem': '1st Year',
    '3rd Sem': '2nd Year',
    '4th Sem': '2nd Year',
    '5th Sem': '3rd Year',
    '6th Sem': '3rd Year',
    '7th Sem': '4th Year',
    '8th Sem': '4th Year',
}


def normalize_cohort(study_year, semester):
    """Keep year and semester paired: semesters 1–2 are 1st Year, 3–4 are 2nd Year, and so on."""
    semester = (semester or '').strip()
    if semester not in VALID_SEMESTERS:
        semester = '1st Sem'
    study_year = SEMESTER_TO_YEAR[semester]
    if study_year not in VALID_STUDY_YEARS:
        study_year = '1st Year'
    return study_year, semester


def semester_display(semester):
    semester = semester or '1st Sem'
    if semester.endswith(' Sem'):
        return semester[:-4] + ' Semester'
    return semester


def cohort_students_for(faculty_user):
    """Students whose year and semester match the faculty member's assignment."""
    year = (faculty_user.study_year or '1st Year') if faculty_user else '1st Year'
    sem = (faculty_user.semester or '1st Sem') if faculty_user else '1st Sem'
    students = User.query.filter(
        User.role == 'student',
        db.func.coalesce(User.study_year, '1st Year') == year,
        db.func.coalesce(User.semester, '1st Sem') == sem,
    ).all()
    return year, sem, students


def _purge_learning_records(user_ids):
    """Delete quiz, progress, and view rows for the given user ids."""
    if not user_ids:
        return
    attempt_ids = [
        a.id for a in Attempt.query.filter(Attempt.user_id.in_(user_ids)).all()
    ]
    if attempt_ids:
        AttemptAnswer.query.filter(
            AttemptAnswer.attempt_id.in_(attempt_ids)
        ).delete(synchronize_session=False)
    Attempt.query.filter(Attempt.user_id.in_(user_ids)).delete(synchronize_session=False)
    QuizAttempt.query.filter(QuizAttempt.user_id.in_(user_ids)).delete(synchronize_session=False)
    LessonProgress.query.filter(LessonProgress.user_id.in_(user_ids)).delete(synchronize_session=False)
    Certificate.query.filter(Certificate.user_id.in_(user_ids)).delete(synchronize_session=False)
    TopicProgress.query.filter(TopicProgress.user_id.in_(user_ids)).delete(synchronize_session=False)
    ResourceView.query.filter(ResourceView.user_id.in_(user_ids)).delete(synchronize_session=False)



@app.context_processor
def inject_user_state():
    """Injects active user and preferred language into all templates."""
    active_user = None
    if 'user_id' in session:
        active_user = db.session.get(User, session['user_id'])
    lang = get_current_lang()
    session['preferred_language'] = lang
    return {
        'current_user': active_user,
        'user_lang': lang,
        '_': _
    }




# -----------------------------------------------------------------------------
# First Page / Login & Authentication Routes
# -----------------------------------------------------------------------------
def process_login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['role'] = user.role
            session['preferred_language'] = user.preferred_language
            log_user_activity(user.id, 'login')
            flash(f"Welcome back, {user.name}!", "success")

            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            if user.role in ('teacher', 'faculty'):
                return redirect(url_for('teacher_dashboard'))

            next_page = request.args.get('next')
            if next_page and not next_page.startswith('/teacher') and not next_page.startswith('/faculty'):
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password. Please verify your credentials or choose a test demo account.", "error")

    # If already logged in and visiting via GET, redirect to their dashboard
    if 'user_id' in session and request.method == 'GET':
        if session.get('role') in ('teacher', 'faculty'):
            return redirect(url_for('teacher_dashboard'))
        return redirect(url_for('dashboard'))

    subjects = Subject.query.all()
    total_topics = Topic.query.count()
    total_questions = Question.query.count()
    return render_template(
        'index.html',
        subjects=subjects,
        total_topics=total_topics,
        total_questions=total_questions
    )


@app.route('/', methods=['GET', 'POST'])
def index():
    return process_login()


@app.route('/login', methods=['GET', 'POST'])
def login():
    return process_login()


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        pref_lang = request.form.get('preferred_language', 'en')
        consent = request.form.get('consent')

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return render_template('register.html')

        validation_error = validate_registration_input(name, email, password, confirm_password)
        if validation_error:
            flash(validation_error, "error")
            return render_template('register.html')

        if not consent:
            flash("You must agree to the academic data consent terms to register.", "error")
            return render_template('register.html')

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("An account with that email already exists. Please sign in.", "warning")
            return redirect(url_for('login'))

        study_year, semester = normalize_cohort(
            request.form.get('study_year', ''),
            request.form.get('semester', ''),
        )

        # Determine role based on registration form (default student)
        selected_role = request.form.get('role', 'student').strip().lower()
        if selected_role in ('faculty', 'teacher'):
            # Verify faculty access code
            access_code = request.form.get('faculty_access_code', '').strip()
            raw_expected = os.getenv('FACULTY_ACCESS_CODE', '')
            expected_code = raw_expected.strip().strip('"').strip("'")
            if not expected_code or access_code != expected_code:
                flash('Invalid Faculty Access Code. Registration denied.', 'error')
                return render_template('register.html'), 403
            role_to_set = 'faculty'  # internal role name used in app
        else:
            role_to_set = 'student'
        new_user = User(
            name=name,
            email=email,
            role=role_to_set,
            study_year=study_year,
            semester=semester,
            preferred_language=pref_lang,
            is_synthetic=False
        )
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        session['user_id'] = new_user.id
        session['user_name'] = new_user.name
        session['role'] = new_user.role
        session['preferred_language'] = new_user.preferred_language

        flash("Registration successful! Welcome to Learnloop.", "success")
        if new_user.role in ('teacher', 'faculty'):
            return redirect(url_for('teacher_dashboard'))
        return redirect(url_for('topics'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    flash("You have been signed out successfully.", "info")
    return redirect(url_for('index'))


# -----------------------------------------------------------------------------
# Topic Browser & Course Explorer
# -----------------------------------------------------------------------------
@app.route('/topics')
@login_required
def topics():
    subjects = Subject.query.all()
    user_id = session.get('user_id')

    # Build topic progress map for current user
    progress_map = {}
    last_score_map = {}
    if user_id:
        progress_records = TopicProgress.query.filter_by(user_id=user_id).all()
        for p in progress_records:
            progress_map[p.topic_id] = p

        # Retrieve last score for each topic
        for sub in subjects:
            for t in sub.topics:
                last_att = Attempt.query.filter_by(user_id=user_id, topic_id=t.id)\
                                        .order_by(Attempt.taken_at.desc()).first()
                if last_att:
                    last_score_map[t.id] = last_att.score_pct

    return render_template(
        'topics.html',
        subjects=subjects,
        progress_map=progress_map,
        last_score_map=last_score_map
    )


# -----------------------------------------------------------------------------
# Adaptive Quiz Module
# -----------------------------------------------------------------------------
@app.route('/quiz/<int:topic_id>', methods=['GET'])
@login_required
def take_quiz(topic_id):
    topic = db.session.get(Topic, topic_id)
    if not topic:
        abort(404)

    user_id = session['user_id']
    user_lang = get_current_lang()

    # Retrieve topic progress and last attempt to select adaptive difficulty mix
    progress = TopicProgress.query.filter_by(user_id=user_id, topic_id=topic_id).first()
    last_attempt = Attempt.query.filter_by(user_id=user_id, topic_id=topic_id)\
                                .order_by(Attempt.taken_at.desc()).first()

    current_mastery = progress.mastery_level if progress else 'Low'
    last_score = last_attempt.score_pct if last_attempt else None

    # Smart anti-repeat shuffle engine: track seen question IDs in session
    seen_map = session.get('seen_quiz_questions', {})
    seen_ids = set(seen_map.get(str(topic_id), []))

    # Check for manual tier override (?difficulty=easy|medium|hard)
    active_tier = request.args.get('difficulty')
    if active_tier in ('easy', 'medium', 'hard'):
        pool = Question.query.filter_by(topic_id=topic_id, difficulty=active_tier).all()
        unseen_pool = [q for q in pool if q.id not in seen_ids]
        if len(unseen_pool) < 10:
            seen_ids = set()
            unseen_pool = list(pool)

        if len(unseen_pool) >= 10:
            selected_questions = random.sample(unseen_pool, 10)
        else:
            selected_questions = list(unseen_pool)
            all_pool = Question.query.filter_by(topic_id=topic_id).all()
            rem = [q for q in all_pool if q not in selected_questions]
            selected_questions.extend(random.sample(rem, min(10 - len(selected_questions), len(rem))))
        diff_mix_label = f"Fixed Tier: {active_tier.capitalize()}"
    else:
        active_tier = None
        # Compute student's topic mastery band from engine.py ('Beginner', 'Intermediate', or 'Mastered')
        user_attempts = Attempt.query.filter_by(user_id=user_id, topic_id=topic_id)\
                                     .order_by(Attempt.taken_at.asc()).all()
        if user_attempts:
            mastery_pct = topic_mastery(user_attempts).get('mastery_pct', 0.0)
        elif progress:
            mastery_pct = float(progress.mastery_pct or 0.0)
        else:
            mastery_pct = 0.0

        mastery_band = get_quiz_mastery_band(mastery_pct)
        selected_questions = generate_band_linked_quiz(
            user_id=user_id,
            topic_id=topic_id,
            mastery_band=mastery_band,
            lang=user_lang,
            count=10,
        )

        easy_c = sum(1 for q in selected_questions if q.difficulty == 'easy')
        med_c = sum(1 for q in selected_questions if q.difficulty == 'medium')
        hard_c = sum(1 for q in selected_questions if q.difficulty == 'hard')
        diff_mix_label = f"{mastery_band} Band ({easy_c} easy, {med_c} medium, {hard_c} hard)"

    # Record seen questions in session
    for q in selected_questions:
        seen_ids.add(q.id)
    seen_map[str(topic_id)] = list(seen_ids)
    session['seen_quiz_questions'] = seen_map
    session.modified = True

    # Shuffle question order
    random.shuffle(selected_questions)

    # Build 4-option shuffled structures and trilingual client payload
    quiz_questions = []
    quiz_payload = []

    for q in selected_questions:
        # Randomly shuffle the presentation order of the 4 answer choices (A-D)
        orig_keys = ['A', 'B', 'C', 'D']
        random.shuffle(orig_keys)

        shuffled_options = []
        for display_idx, orig_k in enumerate(orig_keys):
            disp_label = chr(65 + display_idx) # 'A', 'B', 'C', 'D'
            raw_en = getattr(q, f'option_{orig_k.lower()}')
            raw_kn = getattr(q, f'option_{orig_k.lower()}_kn') or raw_en
            raw_hi = getattr(q, f'option_{orig_k.lower()}_hi') or raw_en
            shuffled_options.append({
                'key': orig_k,
                'display_label': disp_label,
                'text_en': clean_quiz_option_text(raw_en),
                'text_kn': clean_quiz_option_text(raw_kn),
                'text_hi': clean_quiz_option_text(raw_hi),
            })

        q_dict = q.to_dict(lang=user_lang, include_answer=False)
        q_dict['shuffled_options'] = shuffled_options
        quiz_questions.append(q_dict)

        quiz_payload.append({
            'id': q.id,
            'difficulty': q.difficulty,
            'text_en': q.text,
            'text_kn': q.text_kn or q.text,
            'text_hi': q.text_hi or q.text,
            'subtopic_en': q.subtopic,
            'subtopic_kn': q.subtopic_kn or q.subtopic,
            'subtopic_hi': q.subtopic_hi or q.subtopic,
            'shuffled_options': shuffled_options
        })

    # Adaptive Mastery-Based Quiz Timer:
    # Beginner (0-49%) or First Diagnostic -> 90s/question
    # Intermediate (50-79%) -> 60s/question
    # Mastered (80-100%) -> 35s/question
    q_count = max(len(quiz_questions), 1)
    if active_tier == 'hard':
        quiz_mastery_band = 'Mastered'
        sec_per_q = 35
    elif active_tier == 'medium':
        quiz_mastery_band = 'Intermediate'
        sec_per_q = 60
    elif active_tier == 'easy':
        quiz_mastery_band = 'Beginner'
        sec_per_q = 90
    else:
        quiz_mastery_band = mastery_band
        sec_per_q = 35 if mastery_band == 'Mastered' else (60 if mastery_band == 'Intermediate' else 90)
    quiz_time_limit_seconds = q_count * sec_per_q

    return render_template(
        'quiz.html',
        topic=topic,
        questions=quiz_questions,
        quiz_payload=quiz_payload,
        difficulty_mix=diff_mix_label,
        current_mastery=current_mastery,
        active_tier=active_tier,
        quiz_time_limit_seconds=quiz_time_limit_seconds,
        quiz_mastery_band=quiz_mastery_band
    )


@app.route('/api/quiz/<int:topic_id>/questions')
def api_quiz_questions(topic_id):
    topic = db.session.get(Topic, topic_id)
    if not topic:
        return jsonify({'error': 'Topic not found'}), 404

    lang = request.args.get('lang') or get_current_lang()
    diff = request.args.get('difficulty')

    if diff in ('easy', 'medium', 'hard'):
        pool = Question.query.filter_by(topic_id=topic_id, difficulty=diff).all()
    else:
        pool = Question.query.filter_by(topic_id=topic_id).all()

    if len(pool) > 10:
        selected = random.sample(pool, 10)
    else:
        selected = pool

    return jsonify({
        'topic_id': topic.id,
        'topic_name': topic.name,
        'difficulty': diff or 'adaptive',
        'lang': lang,
        'questions': [q.to_dict(lang=lang, include_answer=False) for q in selected]
    })


def _format_question_review_item(question, chosen_letter: str, is_correct: bool, user_lang: str) -> dict:
    """Builds a localized 4-option review entry for quiz results."""
    is_kn = (user_lang == 'kn')
    is_hi = (user_lang == 'hi')

    if is_kn:
        q_text = question.text_kn if question.text_kn else question.text
        q_expl = question.explanation_kn if question.explanation_kn else question.explanation
        opts = {
            'A': question.option_a_kn if question.option_a_kn else question.option_a,
            'B': question.option_b_kn if question.option_b_kn else question.option_b,
            'C': question.option_c_kn if question.option_c_kn else question.option_c,
            'D': question.option_d_kn if question.option_d_kn else question.option_d
        }
    elif is_hi:
        q_text = question.text_hi if question.text_hi else question.text
        q_expl = question.explanation_hi if question.explanation_hi else question.explanation
        opts = {
            'A': question.option_a_hi if question.option_a_hi else question.option_a,
            'B': question.option_b_hi if question.option_b_hi else question.option_b,
            'C': question.option_c_hi if question.option_c_hi else question.option_c,
            'D': question.option_d_hi if question.option_d_hi else question.option_d
        }
    else:
        q_text = question.text
        q_expl = question.explanation
        opts = {
            'A': question.option_a,
            'B': question.option_b,
            'C': question.option_c,
            'D': question.option_d
        }

    return {
        'question_id': question.id,
        'subtopic': question.subtopic,
        'text': q_text,
        'chosen_option': chosen_letter,
        'correct_option': question.correct_option,
        'is_correct': is_correct,
        'explanation': q_expl,
        'options': opts
    }


def _build_quiz_result_context(topic, user_id: int, score_pct: float, detailed_answers: list, missed_subtopics: set, user_lang: str) -> dict:
    """Computes mastery, recommendations, and serializable payload for the quiz results view."""
    past_attempts = Attempt.query.filter_by(user_id=user_id, topic_id=topic.id)\
                                 .order_by(Attempt.taken_at.asc()).all()
    mastery_calc = topic_mastery(past_attempts)

    weak_topics_list = sorted(missed_subtopics)
    rec = recommend(
        topic_name=topic.name,
        mastery_level=mastery_calc['mastery_level'],
        score_pct=score_pct,
        missed_subtopics=weak_topics_list
    )

    mastery_to_diff = {'Low': 'easy', 'Medium': 'medium', 'High': 'hard'}
    preferred_note_diff = mastery_to_diff.get(mastery_calc['mastery_level'], 'easy')

    recommended_resources = []
    for res_type in rec['recommended_sequence']:
        if res_type == 'notes':
            r = (
                Resource.query.filter_by(topic_id=topic.id, type='notes', difficulty=preferred_note_diff).first()
                or Resource.query.filter_by(topic_id=topic.id, type='notes').order_by(Resource.id.asc()).first()
            )
        else:
            r = Resource.query.filter_by(topic_id=topic.id, type=res_type).first()
        if r and r not in recommended_resources:
            recommended_resources.append(r)

    notes_resource = (
        Resource.query.filter_by(topic_id=topic.id, type='notes', difficulty=preferred_note_diff).first()
        or Resource.query.filter_by(topic_id=topic.id, type='notes').order_by(Resource.id.asc()).first()
    )

    result_payload = {
        'topic_id': topic.id,
        'topic_name': topic.name,
        'subject_name': topic.subject.name if topic.subject else 'Engineering',
        'score_pct': score_pct,
        'mastery_calc': mastery_calc,
        'weak_topics': weak_topics_list,
        'recommendation': rec,
        'detailed_answers': detailed_answers,
        'recommended_resources': [
            {
                'id': r.id,
                'type': r.type,
                'title': r.get_title(user_lang),
                'description': r.get_description(user_lang),
                'url': r.get_url(user_lang),
                'needs_review': bool(r.needs_review)
            }
            for r in recommended_resources
        ]
    }

    return {
        'topic': topic,
        'score_pct': score_pct,
        'mastery_calc': mastery_calc,
        'recommendation': rec,
        'recommended_resources': recommended_resources,
        'notes_resource_id': notes_resource.id if notes_resource else None,
        'detailed_answers': detailed_answers,
        'result_payload': result_payload,
        'preferred_style': get_preferred_format(user_id)
    }


@app.route('/quiz/<int:topic_id>/results')
@login_required
def quiz_results(topic_id):
    """Restores the student's most recent quiz results and recommendations for a topic."""
    topic = db.session.get(Topic, topic_id)
    if not topic:
        abort(404)

    user_id = session['user_id']
    user_lang = get_current_lang()

    latest_attempt = Attempt.query.filter_by(user_id=user_id, topic_id=topic_id)\
                                  .order_by(Attempt.taken_at.desc(), Attempt.id.desc()).first()
    if not latest_attempt:
        return redirect(url_for('take_quiz', topic_id=topic_id))

    attempt_answers = AttemptAnswer.query.filter_by(attempt_id=latest_attempt.id)\
                                         .order_by(AttemptAnswer.id.asc()).all()
    detailed_answers = []
    missed_subtopics = set()
    for aa in attempt_answers:
        q = db.session.get(Question, aa.question_id)
        if not q:
            continue
        if not aa.is_correct and q.subtopic:
            missed_subtopics.add(q.subtopic)
        detailed_answers.append(
            _format_question_review_item(q, aa.chosen_option, aa.is_correct, user_lang)
        )

    ctx = _build_quiz_result_context(
        topic=topic,
        user_id=user_id,
        score_pct=latest_attempt.score_pct,
        detailed_answers=detailed_answers,
        missed_subtopics=missed_subtopics,
        user_lang=user_lang
    )
    return render_template('quiz.html', is_result=True, **ctx)


@app.route('/quiz/<int:topic_id>/submit', methods=['GET', 'POST'])
@login_required
def submit_quiz(topic_id):
    if request.method == 'GET':
        return redirect(url_for('take_quiz', topic_id=topic_id))

    topic = db.session.get(Topic, topic_id)
    if not topic:
        abort(404)

    user_id = session['user_id']
    user_lang = get_current_lang()
    difficulty_mix = request.form.get('difficulty_mix', 'adaptive')

    # Server-side verification of answers (strictly 4 options: A-D and numeric index 0-3)
    results = []
    missed_subtopics = set()
    detailed_answers = []

    opt_index_map = {'0': 'A', '1': 'B', '2': 'C', '3': 'D'}

    # Iterate through submitted question answers
    for key, chosen_opt in request.form.items():
        if key.startswith('q_'):
            q_id = int(key.replace('q_', ''))
            question = db.session.get(Question, q_id)
            if question and question.topic_id == topic_id:
                raw_opt = str(chosen_opt).strip().upper()
                chosen_letter = opt_index_map.get(raw_opt, raw_opt)

                # Strict validation against correct letter or numeric index (0-3)
                is_correct = False
                if chosen_letter == (question.correct_option or '').strip().upper():
                    is_correct = True
                elif raw_opt in ('0', '1', '2', '3') and int(raw_opt) == question.correct_index:
                    is_correct = True

                results.append({'is_correct': is_correct})

                if not is_correct and question.subtopic:
                    missed_subtopics.add(question.subtopic)

                detailed_answers.append(
                    _format_question_review_item(question, chosen_letter, is_correct, user_lang)
                )

    score_pct = compute_attempt_score(results)
    time_taken_seconds = request.form.get('time_taken_seconds', type=int)
    if time_taken_seconds is not None:
        time_taken_seconds = max(0, time_taken_seconds)

    # 1. Record Attempt in DB
    attempt = Attempt(
        user_id=user_id,
        topic_id=topic_id,
        score_pct=score_pct,
        difficulty_mix=difficulty_mix,
        time_taken_seconds=time_taken_seconds,
        taken_at=utc_now()
    )
    db.session.add(attempt)
    db.session.flush()

    # Also record into PostgreSQL quiz_attempts table for unified LMS audit
    quiz_attempt = QuizAttempt(
        user_id=user_id,
        subject=topic.subject.name if topic.subject else "Engineering",
        topic=topic.name,
        difficulty=difficulty_mix,
        score_percent=score_pct,
        weak_topics=", ".join(sorted(missed_subtopics)) if missed_subtopics else None,
        time_taken_seconds=time_taken_seconds,
        created_at=utc_now()
    )
    db.session.add(quiz_attempt)

    # 2. Record Attempt Answers
    for ans in detailed_answers:
        att_ans = AttemptAnswer(
            attempt_id=attempt.id,
            question_id=ans['question_id'],
            chosen_option=ans['chosen_option'],
            is_correct=ans['is_correct']
        )
        db.session.add(att_ans)

    # 3. Calculate Weighted Topic Mastery using engine
    past_attempts = Attempt.query.filter_by(user_id=user_id, topic_id=topic_id)\
                                 .order_by(Attempt.taken_at.asc()).all()
    mastery_calc = topic_mastery(past_attempts)

    # 4. Update or Create TopicProgress
    progress = TopicProgress.query.filter_by(user_id=user_id, topic_id=topic_id).first()
    if not progress:
        progress = TopicProgress(
            user_id=user_id,
            topic_id=topic_id,
            mastery_level=mastery_calc['mastery_level'],
            mastery_pct=mastery_calc['mastery_pct'],
            completed=(score_pct >= 40.0),
            last_updated=utc_now()
        )
        db.session.add(progress)
    else:
        progress.mastery_level = mastery_calc['mastery_level']
        progress.mastery_pct = mastery_calc['mastery_pct']
        if score_pct >= 40.0:
            progress.completed = True
        progress.last_updated = utc_now()

    db.session.commit()

    log_user_activity(
        user_id,
        'quiz_attempt',
        subject=topic.subject.name if topic.subject else None,
        topic=topic.name,
        duration_seconds=time_taken_seconds or 0,
    )
    check_and_award_certificates(user_id, target_subject_id=topic.subject_id)

    # 5-6. Build recommendations and serializable result payload
    ctx = _build_quiz_result_context(
        topic=topic,
        user_id=user_id,
        score_pct=score_pct,
        detailed_answers=detailed_answers,
        missed_subtopics=missed_subtopics,
        user_lang=user_lang
    )

    # Render result view inside quiz.html
    return render_template('quiz.html', is_result=True, **ctx)


# -----------------------------------------------------------------------------
# Resource Repository
# -----------------------------------------------------------------------------
@app.route('/resources')
@login_required
def resources():
    subjects = Subject.query.all()
    sub_id = request.args.get('subject_id', type=int)
    top_id = request.args.get('topic_id', type=int)
    res_type = request.args.get('type')
    search_q = request.args.get('q', '').strip()

    query = Resource.query.join(Topic)

    if sub_id:
        query = query.filter(Topic.subject_id == sub_id)
    if top_id:
        query = query.filter(Resource.topic_id == top_id)
    if res_type:
        query = query.filter(Resource.type == res_type)
    if search_q:
        search_filter = f"%{search_q}%"
        query = query.filter((Resource.title.ilike(search_filter)) | (Resource.description.ilike(search_filter)))

    diff_rank = {'easy': 1, 'medium': 2, 'hard': 3}
    all_resources = sorted(
        query.all(),
        key=lambda r: (
            r.topic.subject_id if r.topic else 0,
            r.topic_id or 0,
            diff_rank.get((r.difficulty or '').strip().lower(), 4),
            r.id,
        )
    )

    # Map topic_id -> primary (Easy-first) study notes resource ID for video modal quick-action links
    topic_notes_map = {}
    for r in sorted(
        Resource.query.filter_by(type='notes').all(),
        key=lambda n: (diff_rank.get((n.difficulty or '').strip().lower(), 4), n.id)
    ):
        topic_notes_map.setdefault(r.topic_id, r.id)

    return render_template(
        'resources.html',
        resources=all_resources,
        subjects=subjects,
        selected_sub=sub_id,
        selected_topic=top_id,
        selected_type=res_type,
        search_q=search_q,
        topic_notes_map=topic_notes_map
    )


@app.route('/resource/<int:resource_id>')
@login_required
def view_resource(resource_id):
    resource = db.session.get(Resource, resource_id)
    if not resource:
        abort(404)

    user_lang = get_current_lang()
    nav_source = request.args.get('source', '').strip()
    source_topic_id = request.args.get('topic_id', type=int) or resource.topic_id
    from_quiz_results = (nav_source == 'quiz-results')

    recommended_video_url = None
    recommended_video_title = None
    next_recommended_resource = None

    if from_quiz_results:
        if resource.type != 'video':
            video_res = Resource.query.filter(
                Resource.topic_id == source_topic_id,
                Resource.type == 'video',
                Resource.id != resource.id
            ).first()
            if video_res:
                v_url = video_res.get_url(user_lang)
                if v_url:
                    recommended_video_url = v_url
                    recommended_video_title = video_res.get_title(user_lang)

        next_recommended_resource = (
            Resource.query.filter(
                Resource.topic_id == source_topic_id,
                Resource.type == 'practice',
                Resource.id != resource.id
            ).first()
            or Resource.query.filter(
                Resource.topic_id == source_topic_id,
                Resource.type == 'example',
                Resource.id != resource.id
            ).first()
        )

    # Record resource view only if student is logged in (faculty inspects read-only)
    if 'user_id' in session and session.get('role') == 'student':
        user_id = session['user_id']
        rv = ResourceView(user_id=user_id, resource_id=resource.id, viewed_at=utc_now())
        db.session.add(rv)

        # Mark topic completion if student reads resources
        prog = TopicProgress.query.filter_by(user_id=user_id, topic_id=resource.topic_id).first()
        if prog:
            prog.completed = True
            prog.last_updated = utc_now()
        db.session.commit()
        act_type = 'video_watched' if resource.type == 'video' else 'notes_viewed'
        log_user_activity(
            user_id,
            act_type,
            subject=resource.topic.subject.name if resource.topic and resource.topic.subject else None,
            topic=resource.topic.name if resource.topic else None,
        )

    return render_template(
        'resource_detail.html',
        resource=resource,
        from_quiz_results=from_quiz_results,
        source_topic_id=source_topic_id,
        recommended_video_url=recommended_video_url,
        recommended_video_title=recommended_video_title,
        next_recommended_resource=next_recommended_resource
    )


# -----------------------------------------------------------------------------
# Student Analytics Dashboard
# -----------------------------------------------------------------------------
@app.route('/dashboard')
@login_required
def dashboard():
    if session.get('role') in ('teacher', 'faculty'):
        return redirect(url_for('teacher_dashboard'))
    user_id = session['user_id']
    user = db.session.get(User, user_id)

    # Topics completed count
    completed_topics_count = TopicProgress.query.filter_by(user_id=user_id, completed=True).count()
    total_topics_count = Topic.query.count()

    # User's attempts
    attempts = Attempt.query.filter_by(user_id=user_id).order_by(Attempt.taken_at.desc()).all()
    total_attempts = len(attempts)

    # Average score
    avg_score = round(sum(a.score_pct for a in attempts) / total_attempts, 1) if total_attempts > 0 else 0.0

    # Topic Progress list
    progress_records = TopicProgress.query.filter_by(user_id=user_id).all()
    progress_dict = {p.topic_id: p for p in progress_records}

    # Strengths (High) and Gaps (Low/Medium)
    strengths = []
    gaps = []
    for p in progress_records:
        if p.mastery_level == 'High':
            strengths.append(p)
        else:
            gaps.append(p)

    # Overall mastery band
    if not progress_records:
        overall_mastery = "Not Started"
    else:
        avg_mastery_pct = sum(p.mastery_pct for p in progress_records) / len(progress_records)
        overall_mastery = get_mastery_band(avg_mastery_pct)

    # Prepare Chart Data:
    # 1. Bar Chart: Topics & Mastery %
    topics_all = Topic.query.all()
    chart_topic_labels = [t.name for t in topics_all]
    chart_topic_scores = [progress_dict[t.id].mastery_pct if t.id in progress_dict else 0 for t in topics_all]

    # 2. Line Chart: Chronological score trend (last 10 attempts)
    recent_chronological = Attempt.query.filter_by(user_id=user_id).order_by(Attempt.taken_at.asc()).limit(15).all()
    chart_trend_labels = [f"Attempt {i+1} ({a.topic.name[:12]}..)" for i, a in enumerate(recent_chronological)]
    chart_trend_scores = [a.score_pct for a in recent_chronological]

    user_certificates = Certificate.query.filter_by(user_id=user_id).order_by(Certificate.issued_at.desc()).all()
    cert_by_subject_id = {c.subject_id: c for c in user_certificates if c.subject_id}
    cert_by_subject_name = {c.subject_name: c for c in user_certificates if c.subject_name}

    subject_cert_cards = []
    for sub in Subject.query.order_by(Subject.id.asc()).all():
        sub_topics = sub.topics or []
        mastered_count = sum(
            1 for t in sub_topics
            if t.id in progress_dict and float(progress_dict[t.id].mastery_pct or 0.0) >= 80.0
        )
        matched_cert = cert_by_subject_id.get(sub.id) or cert_by_subject_name.get(sub.name)
        subject_cert_cards.append({
            'subject': sub,
            'total_topics': len(sub_topics),
            'mastered_topics': mastered_count,
            'certificate': matched_cert,
        })

    return render_template(
        'dashboard.html',
        user=user,
        completed_count=completed_topics_count,
        total_topics=total_topics_count,
        total_attempts=total_attempts,
        avg_score=avg_score,
        overall_mastery=overall_mastery,
        strengths=strengths,
        gaps=gaps,
        attempts=attempts[:10],
        chart_topic_labels=chart_topic_labels,
        chart_topic_scores=chart_topic_scores,
        chart_trend_labels=chart_trend_labels,
        chart_trend_scores=chart_trend_scores,
        preferred_style=get_preferred_format(user_id),
        certificates=user_certificates,
        subject_cert_cards=subject_cert_cards
    )


@app.route('/log-interaction', methods=['POST'])
@login_required
def log_interaction():
    """Logs a student's multimodal learning interaction ('video', 'notes', or 'chatbot')."""
    data = request.get_json(silent=True) or {}
    format_type = str(data.get('format_type') or '').strip().lower()
    if format_type not in ('video', 'notes', 'chatbot'):
        return jsonify({'success': False, 'error': 'Invalid format_type. Expected video, notes, or chatbot.'}), 400

    raw_topic_id = data.get('topic_id')
    valid_topic_id = None
    if raw_topic_id is not None and raw_topic_id != '':
        try:
            tid = int(raw_topic_id)
            if db.session.get(Topic, tid):
                valid_topic_id = tid
        except (TypeError, ValueError):
            valid_topic_id = None

    user_id = session['user_id']
    interaction = LearningInteraction(
        user_id=user_id,
        topic_id=valid_topic_id,
        format_type=format_type,
        created_at=utc_now(),
    )
    db.session.add(interaction)
    db.session.commit()

    act_map = {'video': 'video_watched', 'notes': 'notes_viewed', 'chatbot': 'ai_tutor_query'}
    topic_obj = db.session.get(Topic, valid_topic_id) if valid_topic_id else None
    log_user_activity(
        user_id,
        act_map.get(format_type, format_type),
        subject=topic_obj.subject.name if topic_obj and topic_obj.subject else None,
        topic=topic_obj.name if topic_obj else None,
    )

    return jsonify({
        'success': True,
        'format_type': format_type,
        'topic_id': valid_topic_id,
        'preferred_style': get_preferred_format(user_id),
    }), 201


# -----------------------------------------------------------------------------
# Teacher Oversight Portal (Read-Only)
# -----------------------------------------------------------------------------
@app.route('/teacher')
@app.route('/faculty')
@faculty_required
def teacher_dashboard():
    faculty = db.session.get(User, session.get('user_id'))
    cohort_year, cohort_sem, students = cohort_students_for(faculty)
    cohort_ids = [s.id for s in students]

    # 1. Topic class averages and low-mastery counts (this faculty member's cohort only)
    topics = Topic.query.all()
    topic_stats = []

    for t in topics:
        if cohort_ids:
            topic_attempts = Attempt.query.filter(
                Attempt.topic_id == t.id,
                Attempt.user_id.in_(cohort_ids),
            ).all()
            low_count = TopicProgress.query.filter(
                TopicProgress.topic_id == t.id,
                TopicProgress.mastery_level == 'Low',
                TopicProgress.user_id.in_(cohort_ids),
            ).count()
            total_tested = TopicProgress.query.filter(
                TopicProgress.topic_id == t.id,
                TopicProgress.user_id.in_(cohort_ids),
            ).count()
        else:
            topic_attempts = []
            low_count = 0
            total_tested = 0
        avg_pct = round(sum(a.score_pct for a in topic_attempts) / len(topic_attempts), 1) if topic_attempts else None

        topic_stats.append({
            'topic': t,
            'attempts_count': len(topic_attempts),
            'avg_score': avg_pct,
            'low_count': low_count,
            'total_tested': total_tested,
            'needs_attention': (low_count >= 1) or (avg_pct is not None and avg_pct < 50.0)
        })

    # 2. Latest scores, weak topics, and subject breakdown per student in this cohort
    student_summaries = []
    for s in students:
        s_attempts = Attempt.query.filter_by(user_id=s.id).order_by(Attempt.taken_at.desc()).all()
        s_avg = round(sum(a.score_pct for a in s_attempts) / len(s_attempts), 1) if s_attempts else 0.0
        s_last = s_attempts[0] if s_attempts else None

        # Gather weak topics across subjects
        low_progress = TopicProgress.query.filter_by(user_id=s.id, mastery_level='Low').all()
        weak_topics = []
        for lp in low_progress:
            if lp.topic and lp.topic.name not in weak_topics:
                weak_topics.append(lp.topic.name)

        # Also retrieve any weak_topics from QuizAttempt
        qa_records = QuizAttempt.query.filter_by(user_id=s.id).order_by(QuizAttempt.created_at.desc()).all()
        for qa in qa_records:
            if qa.weak_topics:
                for wt in [w.strip() for w in qa.weak_topics.split(',') if w.strip()]:
                    if wt not in weak_topics:
                        weak_topics.append(wt)

        # Subject-wise attempts and performance
        subject_scores = {}
        for att in s_attempts:
            if att.topic and att.topic.subject:
                sub_name = att.topic.subject.name
                if sub_name not in subject_scores:
                    subject_scores[sub_name] = []
                subject_scores[sub_name].append(att.score_pct)

        subject_summary = []
        for sub_name, scores in subject_scores.items():
            mean_sub = round(sum(scores) / len(scores), 1)
            subject_summary.append(f"{sub_name}: {mean_sub}% ({len(scores)})")

        student_summaries.append({
            'student': s,
            'attempts_count': len(s_attempts) + len(qa_records),
            'avg_score': s_avg,
            'last_attempt': s_last,
            'weak_topics': weak_topics,
            'subject_summary': subject_summary
        })

    # 3. All Notes for Curriculum Management (grouped by Subject -> Topic, then Easy -> Medium -> Hard)
    diff_rank = {'easy': 1, 'medium': 2, 'hard': 3}
    all_notes_raw = Resource.query.filter_by(type='notes').order_by(Resource.topic_id.asc(), Resource.id.asc()).all()
    all_notes = sorted(
        all_notes_raw,
        key=lambda n: (
            n.topic.subject_id if n.topic else 0,
            n.topic_id or 0,
            diff_rank.get((n.difficulty or '').strip().lower(), 4),
            n.id,
        )
    )
    note_counts = {
        'all': len(all_notes),
        'easy': sum(1 for n in all_notes if (n.difficulty or '').lower() == 'easy'),
        'medium': sum(1 for n in all_notes if (n.difficulty or '').lower() == 'medium'),
        'hard': sum(1 for n in all_notes if (n.difficulty or '').lower() == 'hard'),
    }

    return render_template(
        'teacher.html',
        topic_stats=topic_stats,
        student_summaries=student_summaries,
        all_notes=all_notes,
        note_counts=note_counts,
        faculty_name=faculty.name if faculty else session.get('user_name', ''),
        cohort_year=cohort_year,
        cohort_semester_label=semester_display(cohort_sem),
    )


@app.route('/teacher/clear-student-data', methods=['GET', 'POST'])
@app.route('/faculty/clear-student-data', methods=['GET', 'POST'])
@faculty_required
def clear_student_data():
    if request.method == 'GET':
        return redirect(url_for('teacher_dashboard'))

    action = request.form.get('action', 'clear_all')
    student_id = request.form.get('student_id', type=int)
    faculty = db.session.get(User, session.get('user_id'))
    _cohort_year, _cohort_sem, cohort_students = cohort_students_for(faculty)
    cohort_ids = {s.id for s in cohort_students}

    def _in_cohort(student):
        return bool(student) and student.role == 'student' and student.id in cohort_ids

    try:
        if action == 'clear_all':
            _purge_learning_records(list(cohort_ids))
            db.session.commit()
            flash("All student diagnostic quiz records, attempt histories, and progress data have been cleared successfully.", "success")
            return redirect(url_for('teacher_dashboard'))

        elif action == 'reset_student' and student_id:
            student = db.session.get(User, student_id)
            if not _in_cohort(student):
                flash("Student record not found or cannot be modified.", "error")
                return redirect(url_for('teacher_dashboard'))

            _purge_learning_records([student.id])
            db.session.commit()
            flash(f"Progress and attempt records for student '{student.name}' have been reset to zero successfully.", "success")
            return redirect(url_for('teacher_dashboard'))

        elif action == 'delete_student' and student_id:
            student = db.session.get(User, student_id)
            if not _in_cohort(student):
                flash("Student record not found or cannot be deleted.", "error")
                return redirect(url_for('teacher_dashboard'))

            name = student.name
            _purge_learning_records([student.id])

            # Delete parent User record
            db.session.delete(student)
            db.session.commit()

            flash(f"Student account '{name}' and all associated records have been removed successfully.", "success")
            return redirect(url_for('teacher_dashboard'))

        else:
            flash("Invalid action specified.", "error")
            return redirect(url_for('teacher_dashboard'))

    except Exception as e:
        db.session.rollback()
        flash(f"An error occurred while updating student data: {str(e)}", "error")
        return redirect(url_for('teacher_dashboard'))


# -----------------------------------------------------------------------------
# Faculty Study Notes & Curriculum Editor Routes
# -----------------------------------------------------------------------------
@app.route('/faculty/notes/edit/<int:resource_id>', methods=['GET', 'POST'])
@faculty_required
def faculty_edit_notes(resource_id):
    resource = db.session.get(Resource, resource_id)
    if not resource:
        abort(404)

    if request.method == 'POST':
        resource.difficulty = request.form.get('difficulty', resource.difficulty or 'medium')
        resource.target_level = request.form.get('target_level', resource.target_level or 'medium')
        resource.title = request.form.get('title', resource.title)
        resource.title_kn = request.form.get('title_kn', resource.title_kn)
        resource.title_hi = request.form.get('title_hi', resource.title_hi)
        resource.description = request.form.get('description', resource.description)
        resource.description_kn = request.form.get('description_kn', resource.description_kn)
        resource.description_hi = request.form.get('description_hi', resource.description_hi)
        resource.content = request.form.get('content', resource.content)
        resource.content_kn = request.form.get('content_kn', resource.content_kn)
        resource.content_hi = request.form.get('content_hi', resource.content_hi)
        resource.url = request.form.get('url', resource.url)
        resource.url_kn = request.form.get('url_kn', resource.url_kn)
        resource.url_hi = request.form.get('url_hi', resource.url_hi)

        try:
            db.session.commit()
            flash(f"Study notes for '{resource.topic.name}' have been updated successfully.", "success")
            return redirect(url_for('faculty_edit_notes', resource_id=resource.id))
        except Exception as e:
            db.session.rollback()
            flash(f"Failed to update study notes: {str(e)}", "error")

    all_topics = Topic.query.all()
    return render_template('faculty_edit_notes.html', resource=resource, is_new=False, all_topics=all_topics)


@app.route('/faculty/notes/create', methods=['GET', 'POST'])
@faculty_required
def faculty_create_notes():
    all_topics = Topic.query.all()
    if request.method == 'POST':
        topic_id = request.form.get('topic_id', type=int)
        topic = db.session.get(Topic, topic_id)
        if not topic:
            flash("Invalid topic selected for study notes.", "error")
            return redirect(url_for('faculty_create_notes'))

        new_resource = Resource(
            topic_id=topic_id,
            type='notes',
            difficulty=request.form.get('difficulty', 'medium'),
            target_level=request.form.get('target_level', 'medium'),
            title=request.form.get('title', f"Study Notes: {topic.name}"),
            title_kn=request.form.get('title_kn', f"ಅಧ್ಯಯನ ಟಿಪ್ಪಣಿಗಳು: {topic.name}"),
            title_hi=request.form.get('title_hi', f"अध्ययन नोट्स: {topic.name}"),
            description=request.form.get('description', ''),
            description_kn=request.form.get('description_kn', ''),
            description_hi=request.form.get('description_hi', ''),
            content=request.form.get('content', ''),
            content_kn=request.form.get('content_kn', ''),
            content_hi=request.form.get('content_hi', ''),
            url=request.form.get('url', ''),
            url_kn=request.form.get('url_kn', ''),
            url_hi=request.form.get('url_hi', '')
        )

        try:
            db.session.add(new_resource)
            db.session.commit()
            flash(f"New study notes for '{topic.name}' created successfully.", "success")
            return redirect(url_for('faculty_edit_notes', resource_id=new_resource.id))
        except Exception as e:
            db.session.rollback()
            flash(f"Failed to create study notes: {str(e)}", "error")

    return render_template('faculty_edit_notes.html', resource=None, is_new=True, all_topics=all_topics)


@app.route('/faculty/notes/generate-draft', methods=['POST'])
@faculty_required
def faculty_generate_notes_draft():
    """Generates a structured 4-section trilingual study notes draft (EN/KN/HI) via Groq AI with curriculum fallback."""
    data = request.get_json(silent=True) or {}
    topic_id = data.get('topic_id')
    difficulty = (data.get('difficulty') or 'medium').strip().lower()
    if difficulty not in ('easy', 'medium', 'hard'):
        difficulty = 'medium'

    try:
        topic_id_int = int(topic_id)
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Invalid topic_id provided.'}), 400

    topic = db.session.get(Topic, topic_id_int)
    if not topic:
        return jsonify({'success': False, 'error': 'Topic not found.'}), 404

    subject_name = topic.subject.name if topic.subject else 'Engineering'
    from data.tiered_study_notes import generate_fallback_draft
    fallback_draft = generate_fallback_draft(topic.name, subject_name, difficulty)

    # Attempt live Groq generation if API key is active outside test mode
    from chatbot import get_configured_api_key, get_groq_model, GROQ_BASE_URL
    api_key = get_configured_api_key()
    if api_key and not app.config.get('TESTING') and os.environ.get('TESTING') != '1':
        tier_desc = {
            'easy': 'Easy (Foundational Concepts)',
            'medium': 'Medium (Applied Problem Solving)',
            'hard': 'Hard (Advanced & Exam Mastery)'
        }[difficulty]
        prompt = (
            f"Generate VTU engineering study notes for topic '{topic.name}' ({subject_name}) at '{tier_desc}' difficulty.\n"
            f"Return ONLY valid JSON with exact keys: title, title_kn, title_hi, description, description_kn, description_hi, content, content_kn, content_hi.\n"
            f"Each content field must use Markdown with 4 clear sections: "
            f"1. Concept Explanation, 2. Key Rules & Formulas (use $$...$$ for formulas), 3. Annotated Example (code or numerical), 4. Quiz & Exam Quick-Check Points.\n"
            f"Keep all 3 languages (English, Kannada, Hindi) complete and accurate."
        )
        try:
            req_payload = {
                "model": get_groq_model(),
                "messages": [
                    {"role": "system", "content": "You are a Senior VTU Engineering Educator. Output strict JSON only."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.35,
                "max_tokens": 2200,
                "response_format": {"type": "json_object"}
            }
            req = urllib.request.Request(
                f"{GROQ_BASE_URL}/chat/completions",
                data=json.dumps(req_payload).encode('utf-8'),
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {api_key}',
                    'User-Agent': 'Learnloop/1.0'
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                res_json = json.loads(resp.read().decode('utf-8'))
                raw_text = res_json.get('choices', [{}])[0].get('message', {}).get('content', '')
                parsed = json.loads(raw_text)
                if isinstance(parsed, dict) and parsed.get('content'):
                    merged = {k: (parsed.get(k) or fallback_draft[k]) for k in fallback_draft}
                    return jsonify({'success': True, 'source': 'groq_ai', 'draft': merged})
        except Exception as exc:
            print(f"[Faculty AI Draft Notice] Falling back to curriculum template: {exc}", flush=True)

    return jsonify({'success': True, 'source': 'curriculum_template', 'draft': fallback_draft})


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'), 'favicon.svg', mimetype='image/svg+xml')


@app.route('/sw.js')
def service_worker():
    return send_from_directory(os.path.join(app.root_path, 'static'), 'sw.js', mimetype='application/javascript')


@app.route('/.well-known/assetlinks.json')
def asset_links():
    resp = send_from_directory(
        os.path.join(app.root_path, 'static', '.well-known'),
        'assetlinks.json',
        mimetype='application/json'
    )
    resp.headers['Cache-Control'] = 'public, max-age=3600'
    return resp


# -----------------------------------------------------------------------------
# Multilingual AI-Integrated Chatbot JSON API
# -----------------------------------------------------------------------------
@app.route('/api/chat', methods=['GET', 'POST'])
@app.route('/ask-tutor', methods=['POST'])
def api_chat():
    if request.method == 'GET':
        return jsonify({
            'status': 'active',
            'service': 'Learnloop Multilingual AI Chatbot',
            'languages': ['en', 'hi', 'kn']
        })

    data = request.get_json() or {}
    query_text = data.get('message', '').strip()
    requested_lang = data.get('lang', session.get('preferred_language', 'en'))
    api_key = data.get('api_key') or request.headers.get('X-AI-API-Key') or session.get('ai_api_key')
    if not api_key and not app.config.get('TESTING') and os.environ.get('TESTING') != '1':
        api_key = os.environ.get('GROQ_API_KEY') or os.environ.get('AI_API_KEY') or os.environ.get('OPENAI_API_KEY')

    history = data.get('history') if isinstance(data.get('history'), list) else None
    result = answer_query(query_text, requested_lang=requested_lang, api_key=api_key, history=history)

    # Anonymized logging (no student identifiers)
    log_entry = ChatLog(
        language=result['lang'],
        query_text=query_text[:500],
        matched=result['matched'],
        created_at=utc_now()
    )
    db.session.add(log_entry)
    db.session.commit()

    if session.get('user_id'):
        log_user_activity(session['user_id'], 'ai_tutor_query', topic=query_text[:120])

    return jsonify({
        'answer': result['answer'],
        'matched': result['matched'],
        'lang': result['lang'],
        'confidence': result.get('confidence', 0.0),
        'source': result.get('source', 'knowledge_base')
    })


@app.route('/api/set-api-key', methods=['GET', 'POST'])
def api_set_key():
    if request.method == 'GET':
        return jsonify({'has_key': bool(session.get('ai_api_key'))})

    data = request.get_json() or {}
    key = data.get('api_key', '').strip()
    if key:
        session['ai_api_key'] = key
        return jsonify({'success': True, 'message': 'AI API key saved for this session.'})
    else:
        session.pop('ai_api_key', None)
        return jsonify({'success': True, 'message': 'AI API key removed from session.'})



@app.route('/certificate/<string:cert_code>')
@login_required
def view_certificate(cert_code):
    cert = Certificate.query.filter(
        (Certificate.certificate_id == cert_code) | (Certificate.cert_uuid == cert_code)
    ).first()
    if not cert:
        abort(404)

    viewer_id = session.get('user_id')
    viewer_role = str(session.get('role', '')).strip().lower()
    if cert.user_id != viewer_id and viewer_role not in ('admin', 'faculty', 'teacher'):
        abort(403)

    student = db.session.get(User, cert.user_id)
    subject_title = cert.subject_name or (cert.subject.name if cert.subject else (cert.course.name if cert.course else 'Engineering Mastery'))
    return render_template(
        'certificate.html',
        cert=cert,
        student=student,
        subject_title=subject_title,
        verification_id=cert.certificate_id or cert.cert_uuid,
        issue_dt=cert.issue_date or cert.issued_at,
    )


@app.route('/admin')
@admin_required
def admin_dashboard():
    students = User.query.filter_by(role='student').order_by(User.created_at.desc()).all()
    all_subjects = Subject.query.order_by(Subject.id.asc()).all()
    search_q = request.args.get('q', '').strip().lower()
    subject_filter = request.args.get('subject', '').strip()

    now_dt = utc_now()
    today_start = now_dt.replace(hour=0, minute=0, second=0, microsecond=0)

    active_today_ids = {
        row.user_id
        for row in UserActivityLog.query.filter(UserActivityLog.timestamp >= today_start).all()
    }
    all_progress = TopicProgress.query.all()
    avg_mastery_all = round(
        sum(float(p.mastery_pct or 0.0) for p in all_progress) / len(all_progress), 1
    ) if all_progress else 0.0
    total_certificates = Certificate.query.count()

    student_rows = []
    for s in students:
        if search_q and (search_q not in (s.name or '').lower() and search_q not in (s.email or '').lower()):
            continue

        s_attempts = Attempt.query.filter_by(user_id=s.id).order_by(Attempt.taken_at.desc()).all()
        s_logs = UserActivityLog.query.filter_by(user_id=s.id).order_by(UserActivityLog.timestamp.desc()).all()
        s_prog = TopicProgress.query.filter_by(user_id=s.id).all()

        subjects_taken = sorted({
            p.topic.subject.name for p in s_prog if p.topic and p.topic.subject
        } | {
            a.topic.subject.name for a in s_attempts if a.topic and a.topic.subject
        })
        if subject_filter and subject_filter not in subjects_taken:
            continue

        avg_score = round(sum(a.score_pct for a in s_attempts) / len(s_attempts), 1) if s_attempts else 0.0
        time_spent_sec = sum(int(l.duration_seconds or 0) for l in s_logs)
        ai_tutor_count = sum(1 for l in s_logs if l.action_type == 'ai_tutor_query')
        last_active = s_logs[0].timestamp if s_logs else (s_attempts[0].taken_at if s_attempts else s.created_at)

        subject_mastery = {}
        for sub in all_subjects:
            sub_progs = [p for p in s_prog if p.topic and p.topic.subject_id == sub.id]
            if sub_progs:
                sub_pct = round(sum(float(p.mastery_pct or 0.0) for p in sub_progs) / len(sub_progs), 1)
                subject_mastery[sub.name] = {
                    'pct': sub_pct,
                    'band': get_quiz_mastery_band(sub_pct),
                }

        s_certs = Certificate.query.filter_by(user_id=s.id).order_by(Certificate.issued_at.desc()).all()
        completed_subjects = [
            c.subject_name or (c.subject.name if c.subject else 'Subject')
            for c in s_certs
        ]

        student_rows.append({
            'student': s,
            'subjects_enrolled': subjects_taken,
            'quiz_attempts': len(s_attempts),
            'avg_score': avg_score,
            'time_spent_sec': time_spent_sec,
            'ai_tutor_count': ai_tutor_count,
            'last_active': last_active,
            'subject_mastery': subject_mastery,
            'certificates_count': len(s_certs),
            'completed_subjects': completed_subjects,
        })

    return render_template(
        'admin.html',
        total_students=len(students),
        active_today_count=len(active_today_ids),
        avg_mastery_all=avg_mastery_all,
        total_certificates=total_certificates,
        student_rows=student_rows,
        all_subjects=all_subjects,
        search_q=request.args.get('q', ''),
        subject_filter=subject_filter,
    )


@app.route('/admin/student/<int:student_id>')
@admin_required
def admin_student_detail(student_id):
    student = db.session.get(User, student_id)
    if not student:
        abort(404)

    attempts = Attempt.query.filter_by(user_id=student_id).order_by(Attempt.taken_at.desc()).all()
    logs = UserActivityLog.query.filter_by(user_id=student_id).order_by(UserActivityLog.timestamp.desc()).limit(100).all()
    progress_rows = TopicProgress.query.filter_by(user_id=student_id).all()
    weak_topics = [p for p in progress_rows if p.mastery_level == 'Low']
    certificates = Certificate.query.filter_by(user_id=student_id).order_by(Certificate.issued_at.desc()).all()

    return render_template(
        'admin_student.html',
        student=student,
        attempts=attempts,
        logs=logs,
        progress_rows=progress_rows,
        weak_topics=weak_topics,
        certificates=certificates,
    )


SEARCH_STOP_WORDS = {
    'how', 'to', 'find', 'what', 'is', 'are', 'was', 'were', 'in', 'on', 'at', 'of', 'for',
    'the', 'a', 'an', 'and', 'or', 'by', 'with', 'from', 'about', 'explain', 'define',
    'calculate', 'solve', 'why', 'when', 'where', 'which', 'can', 'you', 'me', 'tell', 'do', 'does'
}


def extract_search_keywords(raw_query: str):
    tokens = re.findall(r'[A-Za-z0-9_+#]+', (raw_query or '').lower())
    keywords = [t for t in tokens if t not in SEARCH_STOP_WORDS and len(t) >= 2]
    if not keywords and tokens:
        keywords = tokens
    # Deduplicate preserving order
    seen = set()
    unique_kw = []
    for kw in keywords:
        if kw not in seen:
            seen.add(kw)
            unique_kw.append(kw)
    return unique_kw


def _highlight_snippet(text: str, keywords: list, max_len: int = 240) -> str:
    clean = re.sub(r'<svg[\s\S]*?</svg>', ' [Diagram] ', text or '', flags=re.IGNORECASE)
    clean = re.sub(r'<[^>]+>', ' ', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    if not clean:
        return ''
    lower_c = clean.lower()
    pos = -1
    for kw in keywords:
        idx = lower_c.find(kw)
        if idx != -1:
            pos = idx
            break
    start = max(0, pos - 60) if pos != -1 else 0
    snippet = clean[start:start + max_len]
    if start > 0:
        snippet = '...' + snippet
    if start + max_len < len(clean):
        snippet = snippet + '...'
    escaped = html.escape(snippet)
    for kw in sorted(keywords, key=len, reverse=True):
        escaped = re.sub(
            rf'({re.escape(html.escape(kw))})',
            r'<mark class="bg-amber-200/80 text-[#10222c] px-0.5 rounded">\1</mark>',
            escaped,
            flags=re.IGNORECASE,
        )
    return escaped


@app.route('/search')
@login_required
def smart_search():
    raw_q = request.args.get('q', '').strip()
    user_lang = get_current_lang()
    keywords = extract_search_keywords(raw_q)

    note_results = []
    diagram_results = []
    video_results = []
    topic_results = []

    if keywords:
        # Build OR conditions across Resources, Topics, and Questions
        res_filters = []
        topic_filters = []
        q_filters = []
        for kw in keywords:
            pat = f"%{kw}%"
            res_filters.extend([
                Resource.title.ilike(pat),
                Resource.description.ilike(pat),
                Resource.content.ilike(pat),
                Resource.title_kn.ilike(pat),
                Resource.content_kn.ilike(pat),
                Resource.title_hi.ilike(pat),
                Resource.content_hi.ilike(pat),
            ])
            topic_filters.extend([Topic.name.ilike(pat), Topic.description.ilike(pat)])
            q_filters.extend([
                Question.text.ilike(pat),
                Question.subtopic.ilike(pat),
                Question.explanation.ilike(pat),
            ])

        matched_resources = Resource.query.filter(db.or_(*res_filters)).all()
        for r in matched_resources:
            title_val = r.get_title(user_lang)
            desc_val = r.get_description(user_lang)
            content_val = r.get_content(user_lang)
            combined_lower = f"{title_val} {desc_val} {content_val}".lower()
            score = sum(1 for kw in keywords if kw in combined_lower)
            if r.type == 'video':
                video_results.append((score, r))
            else:
                snippet = _highlight_snippet(content_val or desc_val, keywords)
                note_results.append((score, r, snippet))
                # Extract inline SVG diagrams inside matching notes/examples
                svgs = re.findall(r'<svg[\s\S]*?</svg>', content_val or '', flags=re.IGNORECASE)
                for svg_markup in svgs[:2]:
                    diagram_results.append({
                        'title': title_val,
                        'topic_name': r.topic.name if r.topic else '',
                        'svg': svg_markup,
                        'source_url': url_for('view_resource', resource_id=r.id),
                    })

        note_results.sort(key=lambda item: (-item[0], item[1].id))
        video_results.sort(key=lambda item: (-item[0], item[1].id))

        matched_questions = Question.query.filter(
            Question.diagram_svg.isnot(None),
            db.or_(*q_filters)
        ).limit(8).all()
        for q in matched_questions:
            if q.diagram_svg:
                diagram_results.append({
                    'title': q.subtopic or 'Circuit / Logic Diagram',
                    'topic_name': q.topic.name if q.topic else '',
                    'svg': q.diagram_svg,
                    'source_url': url_for('take_quiz', topic_id=q.topic_id),
                })

        topic_results = Topic.query.filter(db.or_(*topic_filters)).all()

    if request.args.get('format') == 'json' or request.headers.get('Accept') == 'application/json':
        return jsonify({
            'query': raw_q,
            'keywords': keywords,
            'notes_count': len(note_results),
            'diagrams_count': len(diagram_results),
            'videos_count': len(video_results),
            'topics': [{'id': t.id, 'name': t.name} for t in topic_results],
            'notes': [{'id': r.id, 'title': r.get_title(user_lang), 'type': r.type, 'difficulty': r.difficulty} for _, r, _ in note_results],
        })

    return render_template(
        'search.html',
        raw_q=raw_q,
        keywords=keywords,
        note_results=note_results,
        diagram_results=diagram_results,
        video_results=video_results,
        topic_results=topic_results,
    )


# -----------------------------------------------------------------------------
# Error Handlers
# -----------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(405)
def method_not_allowed(e):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Method Not Allowed', 'message': 'The method is not allowed for the requested URL.'}), 405
    return redirect(url_for('index'))


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('404.html'), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', '0').lower() in ('1', 'true', 't')
    host = '0.0.0.0' if os.environ.get('PORT') else '127.0.0.1'

    if debug_mode:
        app.run(host=host, port=port, debug=True)
    else:
        try:
            from waitress import serve
            print(f" * Serving production WSGI with Waitress on http://{host}:{port}", flush=True)
            serve(app, host=host, port=port)
        except ImportError:
            app.run(host=host, port=port, debug=False)

