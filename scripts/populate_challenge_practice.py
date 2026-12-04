#!/usr/bin/env python3
"""
Safely Synchronize Topic-Specific Hard Challenge Practice Problem Sets
=======================================================================
Updates existing Resource rows where type='practice' (or creates if missing)
across all 14 topics in English, Kannada, and Hindi without duplicating rows
or modifying user accounts / quiz attempt history.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import Topic, Resource
from data.challenge_practice_sets import CHALLENGE_PRACTICE_SETS


def populate_challenge_practice():
    with app.app_context():
        topics = {t.name: t for t in Topic.query.order_by(Topic.id.asc()).all()}
        created, updated = 0, 0

        for topic_name, payload in CHALLENGE_PRACTICE_SETS.items():
            topic = topics.get(topic_name)
            if not topic:
                print(f"[WARN] Topic '{topic_name}' not found in DB, skipping.")
                continue

            res = Resource.query.filter_by(topic_id=topic.id, type='practice').order_by(Resource.id.asc()).first()
            if not res:
                res = Resource(
                    topic_id=topic.id,
                    type='practice',
                    difficulty='hard',
                    target_level='high',
                    needs_review=False,
                )
                db.session.add(res)
                created += 1
            else:
                updated += 1

            res.difficulty = 'hard'
            res.target_level = 'high'
            res.title = payload['title']
            res.title_kn = payload['title_kn']
            res.title_hi = payload['title_hi']
            res.description = payload['desc']
            res.description_kn = payload['desc_kn']
            res.description_hi = payload['desc_hi']
            res.content = payload['content_en']
            res.content_kn = payload['content_kn']
            res.content_hi = payload['content_hi']

        db.session.commit()
        total_practice = Resource.query.filter_by(type='practice').count()
        print(f"[SUCCESS] Challenge Practice Sets: {updated} updated, {created} created. Total practice rows: {total_practice}")


if __name__ == '__main__':
    populate_challenge_practice()
