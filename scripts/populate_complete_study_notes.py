#!/usr/bin/env python3
"""
Populate Complete Trilingual Study Notes into Database (Easy, Medium, Hard)
===========================================================================
Safely synchronizes complete 4-section VTU study notes across all 14 topics:
- Easy   (Foundational Concepts, target_level='low')
- Medium (Applied Problem Solving, target_level='medium')
- Hard   (Advanced & Exam Mastery, target_level='high')

Each difficulty tier includes English (content), Kannada (content_kn), and Hindi (content_hi).
Idempotent: updates existing records by (topic_id, type='notes', difficulty) without creating duplicates.
"""

import os
import sys

# Ensure root directory is on Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import Topic, Resource, Lesson, Question
from data.complete_study_notes import COMPLETE_STUDY_NOTES
from data.tiered_study_notes import TIERED_STUDY_NOTES
from data.grounded_svg_diagrams import NOTE_DIAGRAMS, attach_svg_to_note_markdown, get_question_diagram_svg


def _upsert_note_resource(topic, difficulty: str, target_level: str, payload: dict) -> str:
    """Finds an existing study note for (topic, difficulty) or creates one without duplicating."""
    res = Resource.query.filter_by(topic_id=topic.id, type='notes', difficulty=difficulty).first()

    # Backfill legacy Easy notes if a single notes row exists without matching difficulty
    if not res and difficulty == 'easy':
        existing_any = Resource.query.filter_by(topic_id=topic.id, type='notes').order_by(Resource.id.asc()).first()
        if existing_any and existing_any.difficulty not in ('medium', 'hard'):
            res = existing_any

    action = "updated"
    if not res:
        res = Resource(
            topic_id=topic.id,
            type='notes',
            difficulty=difficulty,
            target_level=target_level,
            needs_review=False
        )
        db.session.add(res)
        action = "created"

    res.difficulty = difficulty
    res.target_level = target_level
    res.title = payload['title']
    res.title_kn = payload['title_kn']
    res.title_hi = payload['title_hi']
    res.description = payload['desc']
    res.description_kn = payload['desc_kn']
    res.description_hi = payload['desc_hi']
    res.content = payload['content_en']
    res.content_kn = payload['content_kn']
    res.content_hi = payload['content_hi']

    svg_diagram = NOTE_DIAGRAMS.get((topic.name, difficulty))
    if svg_diagram:
        res.content = attach_svg_to_note_markdown(res.content, svg_diagram)
        res.content_kn = attach_svg_to_note_markdown(res.content_kn, svg_diagram)
        res.content_hi = attach_svg_to_note_markdown(res.content_hi, svg_diagram)
    return action


def populate_study_notes():
    with app.app_context():
        print("Starting synchronization of Trilingual Study Notes (Easy, Medium, Hard)...")
        topics = Topic.query.order_by(Topic.id.asc()).all()
        topic_map = {t.name: t for t in topics}

        counts = {
            'easy': {'created': 0, 'updated': 0},
            'medium': {'created': 0, 'updated': 0},
            'hard': {'created': 0, 'updated': 0},
        }
        updated_lessons = 0

        for topic_name, easy_data in COMPLETE_STUDY_NOTES.items():
            topic = topic_map.get(topic_name)
            if not topic:
                print(f"[WARN] Topic '{topic_name}' not found in database! Skipping.")
                continue

            # 1. Easy (Foundational Concepts)
            act_easy = _upsert_note_resource(topic, 'easy', 'low', easy_data)
            counts['easy'][act_easy] += 1

            # 2. Medium (Applied Problem Solving) & 3. Hard (Advanced & Exam Mastery)
            tiered_data = TIERED_STUDY_NOTES.get(topic_name, {})
            if 'medium' in tiered_data:
                act_med = _upsert_note_resource(topic, 'medium', 'medium', tiered_data['medium'])
                counts['medium'][act_med] += 1
            if 'hard' in tiered_data:
                act_hard = _upsert_note_resource(topic, 'hard', 'high', tiered_data['hard'])
                counts['hard'][act_hard] += 1

            # 4. Synchronize Lesson records if modules exist
            easy_svg = NOTE_DIAGRAMS.get((topic_name, 'easy'))
            lessons = Lesson.query.filter(Lesson.title.ilike(f"%{topic_name}%")).all()
            for lesson in lessons:
                lesson.notes_en = attach_svg_to_note_markdown(easy_data['content_en'], easy_svg)
                lesson.notes_kn = attach_svg_to_note_markdown(easy_data['content_kn'], easy_svg)
                lesson.notes_hi = attach_svg_to_note_markdown(easy_data['content_hi'], easy_svg)
                updated_lessons += 1

        # 5. Synchronize grounded diagram_svg on matching quiz questions
        updated_questions = 0
        for q in Question.query.join(Topic).all():
            svg = get_question_diagram_svg(q.text or "", q.topic.name if q.topic else "")
            if svg and q.diagram_svg != svg:
                q.diagram_svg = svg
                updated_questions += 1

        db.session.commit()
        for tier in ('easy', 'medium', 'hard'):
            print(f"[SUCCESS] {tier.capitalize():<6} notes: {counts[tier]['created']} created, {counts[tier]['updated']} updated.")
        print(f"[SUCCESS] Lessons synchronized: {updated_lessons} updated.")
        print(f"[SUCCESS] Question diagrams attached/updated: {updated_questions}.")

        total_notes = Resource.query.filter_by(type='notes').count()
        print(f"\nTotal study notes in database: {total_notes} (across {len(topics)} topics)")


if __name__ == '__main__':
    populate_study_notes()
