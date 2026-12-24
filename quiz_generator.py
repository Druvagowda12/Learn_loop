"""
Real-Time, Non-Repeating, Mastery-Band-Linked AI Quiz Generator
==============================================================
Generates 10-question adaptive MCQs calibrated to the student's topic mastery band
('Beginner', 'Intermediate', or 'Mastered') via Groq Cloud API (openai/gpt-oss-120b),
deduplicates against per-user SeenQuestion history via SHA-256 hashing, persists new
questions to PostgreSQL/SQLite, and seamlessly tops up from the seeded 26-question
topic pool on API failure, timeout, or missing API key.
"""

import hashlib
import json
import random
import re
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict, List, Optional, Set

from chatbot import GROQ_BASE_URL, get_configured_api_key, get_groq_model
from data.grounded_svg_diagrams import build_quiz_svg, get_question_diagram_svg
from models import Question, SeenQuestion, Topic, db

# Difficulty calibration profiles per mastery band (total = 10 questions)
BAND_CALIBRATION: Dict[str, Dict[str, Any]] = {
    'Beginner': {
        'label': 'Beginner (0-49%)',
        'prompt_mix': '7 foundational concept MCQs (difficulty: "easy") + 3 single-step formula or syntax MCQs (difficulty: "easy" or "medium")',
        'fallback_mix': {'easy': 7, 'medium': 3, 'hard': 0},
    },
    'Intermediate': {
        'label': 'Intermediate (50-79%)',
        'prompt_mix': '4 core concept MCQs (difficulty: "easy" or "medium") + 6 multi-step numerical, circuit analysis, or code-tracing MCQs (difficulty: "medium")',
        'fallback_mix': {'easy': 2, 'medium': 6, 'hard': 2},
    },
    'Mastered': {
        'label': 'Mastered (80-100%)',
        'prompt_mix': '3 analytical problems (difficulty: "medium" or "hard") + 7 advanced edge-case, optimization, or design MCQs (difficulty: "hard")',
        'fallback_mix': {'easy': 0, 'medium': 3, 'hard': 7},
    },
}

# Domain-specific prompt engineering rules across all 14 LearnLoop topics
TOPIC_PROMPT_RULES: Dict[str, str] = {
    # C Programming
    'Arrays in C': (
        'Include randomized runnable C array snippets, 0-based indexing bounds, '
        'row-major 2D address arithmetic, array decay to pointer, and output/memory tracing.'
    ),
    'Pointers and Memory': (
        'Include randomized runnable C pointer snippets with &, *, pointer arithmetic stride, '
        'const pointer rules, malloc/calloc/free lifecycle, and memory tracing.'
    ),
    'Functions and Recursion': (
        'Include randomized runnable C functions comparing call-by-value vs call-by-reference, '
        'activation stack frames, base cases, static variables, and recursion output tracing.'
    ),
    'Control Flow and Loops': (
        'Include randomized runnable C snippets strictly using if-else, switch fallthrough, '
        'for/while/do-while iteration counts, short-circuit evaluation, and break/continue tracing. '
        'Do NOT include 2D arrays, matrices, pointers, structs, recursion, or file I/O.'
    ),
    # Digital Electronics
    'Number Systems & Codes': (
        'Include randomized binary/octal/hex/decimal conversions, 1s and 2s complement range/arithmetic, '
        'BCD (8421) validity, Gray code conversions, and Hamming parity checks.'
    ),
    'Boolean Algebra & Logic Simplification': (
        'Include randomized De Morgan simplifications, canonical SOP/POS minterm/maxterm forms, '
        '3-var/4-var K-Map grouping with don\'t-cares, and prime implicant identification.'
    ),
    'Logic Gates & Universal Realization': (
        'Include randomized truth-table evaluations, minimum NAND-only or NOR-only gate counts, '
        'XOR/XNOR parity checks, and positive/negative logic duality.'
    ),
    'Combinational Logic Circuits': (
        'Include randomized Half/Full Adder sum & carry outputs, Carry Look-Ahead propagate/generate, '
        '4:1 or 8:1 MUX function realization, decoders, and priority encoders.'
    ),
    # Engineering Mathematics (KaTeX $...$ required)
    'Matrices & Linear Systems': (
        'Format ALL mathematical expressions, matrices, determinants, and eigenvalues in KaTeX $...$ '
        '(or $$...$$). Randomize matrix entries for rank consistency, determinants, and Cayley-Hamilton.'
    ),
    'Differential Calculus': (
        'Format ALL mathematical expressions, derivatives, partial derivatives, and Jacobians in KaTeX $...$. '
        'Randomize polynomial/trigonometric/exponential terms, Euler homogeneous degrees, and extrema tests.'
    ),
    'Integral Calculus': (
        'Format ALL mathematical expressions, definite integrals, and Beta/Gamma formulas in KaTeX $...$. '
        'Randomize integral limits, LIATE integration-by-parts terms, and even/odd symmetric bounds.'
    ),
    # Basic Circuit Analysis
    "Ohm's & Kirchhoff's Laws": (
        'Randomize DC voltage source values (V), resistor ohms (Ω), and branch currents (A) for '
        'Ohm\'s law power dissipation, KCL junction balance, and KVL closed-loop equations.'
    ),
    'Series-Parallel Circuit Analysis': (
        'Randomize DC source and resistor ohm values for equivalent series/parallel resistance, '
        'Voltage Divider Rule (VDR), Current Divider Rule (CDR), and Delta-Star conversions.'
    ),
    'Mesh & Nodal Analysis': (
        'Randomize DC source and resistor ohm values for planar mesh KVL equations, '
        'node-voltage KCL equations, supermesh, and supernode constraint setups.'
    ),
}

LANG_NAMES = {
    'en': 'English',
    'hi': 'Hindi (हिन्दी)',
    'kn': 'Kannada (ಕನ್ನಡ)',
}


def compute_question_hash(question_text: str) -> str:
    """Normalizes question text and returns its 64-char SHA-256 hex digest."""
    normalized = re.sub(r'\s+', ' ', (question_text or '').strip().lower())
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()


def clean_quiz_option_text(raw: str) -> str:
    """Strips Markdown code fences and unescapes literal \\n/\\t in quiz option strings."""
    if not raw:
        return ''
    text = str(raw).strip()
    # Unescape literal \r\n, \n, \t that AI models sometimes double-escape inside JSON strings
    text = text.replace('\\r\\n', '\n').replace('\\n', '\n').replace('\\t', '    ')
    # Strip markdown fenced code blocks like ```c ... ``` or ``` ... ```
    text = re.sub(r'```[a-zA-Z0-9_-]*\s*\n?', '', text)
    text = text.replace('```', '')
    return text.strip()


def _normalize_band(mastery_band: str) -> str:
    val = (mastery_band or 'Beginner').strip().capitalize()
    if val in BAND_CALIBRATION:
        return val
    low = val.lower()
    if low in ('low', 'beginner'):
        return 'Beginner'
    if low in ('medium', 'intermediate'):
        return 'Intermediate'
    if low in ('high', 'mastered', 'advanced'):
        return 'Mastered'
    return 'Beginner'


def _build_prompt(
    topic: Topic,
    mastery_band: str,
    lang: str,
    count: int,
    exclusion_stems: List[str],
) -> List[Dict[str, str]]:
    band_cfg = BAND_CALIBRATION[mastery_band]
    lang_name = LANG_NAMES.get(lang, 'English')
    subject_name = topic.subject.name if topic.subject else 'Engineering'
    domain_rule = TOPIC_PROMPT_RULES.get(
        topic.name,
        f'Generate fresh, technically rigorous engineering MCQs specific to {topic.name}.',
    )
    seed_nonce = uuid.uuid4().hex[:8]

    exclusion_block = ''
    if exclusion_stems:
        joined = '\n'.join(f'- {stem}' for stem in exclusion_stems[:20])
        exclusion_block = (
            '\n\nDO NOT repeat, paraphrase, or reuse the exact same numbers/scenarios as these '
            f'previously seen questions:\n{joined}'
        )

    diagram_schema = ''
    if subject_name in ('Basic Circuit Analysis', 'Digital Electronics'):
        diagram_schema = (
            '  "diagram_type": one of "voltage_divider", "series_parallel", "two_loop_mesh", "two_stage_gate", "mux", or null,\n'
            '  "diagram_params": object of exact component values matching the question text '
            '(e.g. {"vin": "12V", "r1": "4Ω", "r2": "8Ω"}, {"vin": "24V", "r1": "6Ω", "r2": "12Ω", "r3": "4Ω"}, '
            '{"v1": "20V", "v2": "10V", "r1": "4Ω", "r2": "6Ω", "r3": "2Ω"}, '
            '{"gate1": "AND", "gate2": "OR", "inputs": ["A", "B", "C"]}, '
            '{"size": "4:1", "select_lines": ["S1", "S0"]}), or null.\n'
        )

    system_prompt = (
        'You are an expert VTU Belagavi engineering exam author. '
        'Return ONLY a strict JSON object with a single top-level key "questions" containing '
        f'an array of exactly {count} unique 4-option multiple-choice questions.\n'
        'Each item in "questions" MUST have exact keys:\n'
        '  "text": string (question stem),\n'
        '  "option_a": string,\n'
        '  "option_b": string,\n'
        '  "option_c": string,\n'
        '  "option_d": string,\n'
        '  "correct_option": one of "A", "B", "C", "D",\n'
        '  "difficulty": one of "easy", "medium", "hard",\n'
        '  "subtopic": short string,\n'
        f'{diagram_schema}'
        '  "explanation": concise step-by-step justification string.\n'
        f'CRITICAL: Write all "text", "option_a".."option_d", "subtopic", and "explanation" fields in {lang_name}. '
        'Keep C code snippets and standard symbols (A, B, C, D, V, Ω) intact. '
        f'STRICT TOPIC SCOPE: Generate questions strictly confined to {topic.name} under {subject_name}. '
        'Do not include concepts from later chapters or other subtopics. '
        'Whenever a question or explanation includes a code snippet (especially C programs), format it '
        'inside fenced markdown blocks (```c\\n...\\n```) with proper newline breaks and 4-space indentation, '
        'never on a single line. '
        'For "option_a".."option_d": return clean, plain strings WITHOUT Markdown triple backticks (```c or ```) '
        'and WITHOUT double-escaped \\\\n sequences—use real newlines if an option has multi-line code.'
    )

    user_prompt = (
        f'Subject: {subject_name}\n'
        f'Topic / Subtopic: {topic.name}\n'
        f'Mastery Band: {band_cfg["label"]}\n'
        f'Required Difficulty Mix: {band_cfg["prompt_mix"]}\n'
        f'Domain Instructions: {domain_rule}\n'
        f'Strict Constraint: 100% of questions must test ONLY "{topic.name}" under "{subject_name}".\n'
        f'Randomization Seed: {seed_nonce}'
        f'{exclusion_block}'
    )

    return [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_prompt},
    ]


def _call_groq_json(messages: List[Dict[str, str]], api_key: str, timeout: int = 20) -> Optional[Dict[str, Any]]:
    """Calls Groq Cloud OpenAI-compatible API with strict JSON response_format."""
    url = f'{GROQ_BASE_URL}/chat/completions'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}',
        'User-Agent': 'Learnloop/1.0',
    }
    raw_models = get_groq_model()
    models_to_try = [m.strip() for m in raw_models.split(',') if m.strip()] or ['openai/gpt-oss-120b']

    for model in models_to_try:
        payload = {
            'model': model,
            'messages': messages,
            'temperature': 0.7,
            'max_tokens': 3500,
            'response_format': {'type': 'json_object'},
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers,
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                res_json = json.loads(resp.read().decode('utf-8'))
                choices = res_json.get('choices') or []
                if not choices:
                    continue
                content = (choices[0].get('message') or {}).get('content', '').strip()
                if not content:
                    continue
                parsed = json.loads(content)
                if isinstance(parsed, dict) and isinstance(parsed.get('questions'), list):
                    return parsed
        except urllib.error.HTTPError as e:
            print(f'[QuizGenerator Groq HTTP {e.code}] model={model}', flush=True)
        except Exception as e:
            print(f'[QuizGenerator Groq Error] model={model}: {e}', flush=True)

    return None


def _validate_and_persist_ai_questions(
    raw_items: List[Any],
    topic: Topic,
    lang: str,
    seen_hashes: Set[str],
    limit: int,
) -> List[Question]:
    """Filters duplicates via SHA-256 and saves valid new Question rows."""
    saved: List[Question] = []

    for item in raw_items:
        if len(saved) >= limit:
            break
        if not isinstance(item, dict):
            continue

        q_text = str(item.get('text') or '').strip()
        opt_a = clean_quiz_option_text(item.get('option_a') or '')
        opt_b = clean_quiz_option_text(item.get('option_b') or '')
        opt_c = clean_quiz_option_text(item.get('option_c') or '')
        opt_d = clean_quiz_option_text(item.get('option_d') or '')
        correct = str(item.get('correct_option') or '').strip().upper()
        diff = str(item.get('difficulty') or 'medium').strip().lower()
        subtopic = str(item.get('subtopic') or topic.name).strip()[:100]
        explanation = str(item.get('explanation') or '').strip()

        if not (q_text and opt_a and opt_b and opt_c and opt_d and explanation):
            continue
        if correct not in ('A', 'B', 'C', 'D'):
            continue
        if diff not in ('easy', 'medium', 'hard'):
            diff = 'medium'

        q_hash = compute_question_hash(q_text)
        if q_hash in seen_hashes:
            continue

        # Also avoid duplicating an identical Question already stored in DB for this topic
        existing_dup = Question.query.filter_by(topic_id=topic.id, text=q_text).first()
        if existing_dup:
            seen_hashes.add(q_hash)
            continue

        seen_hashes.add(q_hash)
        svg_str = build_quiz_svg(item.get('diagram_type'), item.get('diagram_params'))
        if not svg_str:
            svg_str = get_question_diagram_svg(q_text, topic.name)

        q_kwargs: Dict[str, Any] = {
            'topic_id': topic.id,
            'text': q_text,
            'option_a': opt_a,
            'option_b': opt_b,
            'option_c': opt_c,
            'option_d': opt_d,
            'option_e': None,
            'correct_option': correct,
            'difficulty': diff,
            'subtopic': subtopic,
            'explanation': explanation,
        }

        if lang == 'kn':
            q_kwargs.update({
                'text_kn': q_text,
                'option_a_kn': opt_a,
                'option_b_kn': opt_b,
                'option_c_kn': opt_c,
                'option_d_kn': opt_d,
                'explanation_kn': explanation,
                'subtopic_kn': subtopic,
            })
        elif lang == 'hi':
            q_kwargs.update({
                'text_hi': q_text,
                'option_a_hi': opt_a,
                'option_b_hi': opt_b,
                'option_c_hi': opt_c,
                'option_d_hi': opt_d,
                'explanation_hi': explanation,
                'subtopic_hi': subtopic,
            })

        new_q = Question(**q_kwargs)
        new_q.svg_diagram = svg_str
        db.session.add(new_q)
        saved.append(new_q)

    if saved:
        db.session.flush()

    return saved


def _select_fallback_questions(
    topic_id: int,
    mastery_band: str,
    already_selected: List[Question],
    seen_hashes: Set[str],
    needed: int,
) -> List[Question]:
    """Tops up up to `needed` questions from existing DB pool, preferring unseen & band mix."""
    if needed <= 0:
        return []

    selected_ids = {q.id for q in already_selected}
    topic = db.session.get(Topic, topic_id)
    all_pool = Question.query.filter_by(topic_id=topic_id).all()
    candidates = [q for q in all_pool if q.id not in selected_ids]
    if topic and topic.name == 'Control Flow and Loops':
        # Exclude stale off-topic matrix/2D-array questions if any were previously cached
        filtered = [
            q for q in candidates
            if not re.search(r'(\[\s*i\s*\]\s*\[\s*j\s*\]|2d\s+array|matrix)', (q.text or '').lower())
        ]
        if filtered:
            candidates = filtered
    if not candidates:
        return []

    unseen = [q for q in candidates if compute_question_hash(q.text) not in seen_hashes]
    seen_fallback = [q for q in candidates if compute_question_hash(q.text) in seen_hashes]

    mix = BAND_CALIBRATION[mastery_band]['fallback_mix']
    picked: List[Question] = []

    def _pick_from_bucket(pool: List[Question], diff: str, qty: int) -> None:
        if qty <= 0 or len(picked) >= needed:
            return
        picked_ids = {q.id for q in picked}
        bucket = [q for q in pool if q.difficulty == diff and q.id not in picked_ids]
        take = min(qty, needed - len(picked), len(bucket))
        if take > 0:
            picked.extend(random.sample(bucket, take))

    # 1. Prefer unseen questions matching the mastery band's difficulty distribution
    for diff_key in ('easy', 'medium', 'hard'):
        _pick_from_bucket(unseen, diff_key, mix.get(diff_key, 0))

    # 2. Fill remaining needed from any unseen questions
    if len(picked) < needed:
        picked_ids = {q.id for q in picked}
        rem_unseen = [q for q in unseen if q.id not in picked_ids]
        take = min(needed - len(picked), len(rem_unseen))
        if take > 0:
            picked.extend(random.sample(rem_unseen, take))

    # 3. Final safety fallback: cycle previously seen questions if topic pool is exhausted
    if len(picked) < needed:
        picked_ids = {q.id for q in picked}
        rem_seen = [q for q in seen_fallback if q.id not in picked_ids]
        take = min(needed - len(picked), len(rem_seen))
        if take > 0:
            picked.extend(random.sample(rem_seen, take))

    return picked


def _record_seen_questions(
    user_id: int,
    topic_id: int,
    mastery_band: str,
    questions: List[Question],
    lang: str,
) -> None:
    """Persists SeenQuestion deduplication logs for every delivered question."""
    if not user_id or not questions:
        return

    for q in questions:
        localized_text = q.to_dict(lang=lang, include_answer=False).get('text') or q.text
        q_hash = compute_question_hash(q.text)
        db.session.add(
            SeenQuestion(
                user_id=user_id,
                topic_id=topic_id,
                mastery_band=mastery_band,
                question_hash=q_hash,
                question_text=localized_text,
            )
        )


def generate_band_linked_quiz(
    user_id: int,
    topic_id: int,
    mastery_band: str = 'Beginner',
    lang: str = 'en',
    count: int = 10,
) -> List[Question]:
    """
    Generates up to `count` non-repeating, mastery-band-calibrated MCQs for `(user_id, topic_id)`.
    Calls Groq (`openai/gpt-oss-120b`) when configured, deduplicates via SHA-256 against
    `SeenQuestion`, saves new questions to `Question`, and tops up / falls back to seeded
    topic questions if Groq is unavailable or returns fewer than `count` unique items.
    """
    topic = db.session.get(Topic, topic_id)
    if not topic:
        return []

    band = _normalize_band(mastery_band)
    norm_lang = lang if lang in ('en', 'hi', 'kn') else 'en'
    target_count = max(1, int(count or 10))

    seen_rows = (
        SeenQuestion.query.filter_by(user_id=user_id, topic_id=topic_id)
        .order_by(SeenQuestion.created_at.desc(), SeenQuestion.id.desc())
        .all()
    )
    seen_hashes: Set[str] = {row.question_hash for row in seen_rows}
    exclusion_stems: List[str] = [row.question_text[:200] for row in seen_rows[:20]]

    selected: List[Question] = []
    api_key = get_configured_api_key()

    if api_key:
        messages = _build_prompt(topic, band, norm_lang, target_count, exclusion_stems)
        ai_json = _call_groq_json(messages, api_key)
        if ai_json and isinstance(ai_json.get('questions'), list):
            selected.extend(
                _validate_and_persist_ai_questions(
                    ai_json['questions'],
                    topic=topic,
                    lang=norm_lang,
                    seen_hashes=seen_hashes,
                    limit=target_count,
                )
            )

    # Top up or fall back to existing seeded questions if fewer than `target_count`
    if len(selected) < target_count:
        top_up = _select_fallback_questions(
            topic_id=topic_id,
            mastery_band=band,
            already_selected=selected,
            seen_hashes=seen_hashes,
            needed=target_count - len(selected),
        )
        selected.extend(top_up)

    _record_seen_questions(
        user_id=user_id,
        topic_id=topic_id,
        mastery_band=band,
        questions=selected,
        lang=norm_lang,
    )
    db.session.commit()

    return selected
