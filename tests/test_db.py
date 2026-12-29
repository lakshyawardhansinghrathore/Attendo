import types
import unittest
from unittest.mock import patch

from tests.helpers import FakeSupabase, ensure_supabase_stub

ensure_supabase_stub()

import src.database.db as db  # noqa: E402


class TestDatabaseHelpers(unittest.TestCase):
    def test_get_teacher_subjects_aggregates_counts_and_cleans_nested_keys(self):
        fake_sb = FakeSupabase([
            types.SimpleNamespace(
                data=[
                    {
                        "subject_id": 10,
                        "name": "AI",
                        "subject_code": "CS401",
                        "subject_students": [{"count": 25}],
                        "attendance_logs": [
                            {"timestamp": "2026-09-01T10:00:00"},
                            {"timestamp": "2026-09-01T10:00:00"},
                            {"timestamp": "2026-09-02T10:00:00"},
                        ],
                    },
                    {
                        "subject_id": 11,
                        "name": "ML",
                        "subject_code": "CS402",
                        "subject_students": [],
                        "attendance_logs": [],
                    },
                ]
            )
        ])

        with patch.object(db, "supabase", fake_sb):
            subjects = db.get_teacher_subjects(1)

        self.assertEqual(subjects[0]["total_students"], 25)
        self.assertEqual(subjects[0]["total_classes"], 2)
        self.assertNotIn("subject_students", subjects[0])
        self.assertNotIn("attendance_logs", subjects[0])

        self.assertEqual(subjects[1]["total_students"], 0)
        self.assertEqual(subjects[1]["total_classes"], 0)

    def test_create_subject_rejects_duplicate_code(self):
        fake_sb = FakeSupabase([
            types.SimpleNamespace(data=[{"subject_id": 5, "name": "AI", "subject_code": "CS401"}])
        ])
        with patch.object(db, "supabase", fake_sb):
            with self.assertRaises(ValueError):
                db.create_subject(" CS401 ", "AI", "A", 1)

    def test_enroll_student_to_subject_skips_when_already_enrolled(self):
        fake_sb = FakeSupabase([
            types.SimpleNamespace(data=[{"student_id": 7}])
        ])
        with patch.object(db, "supabase", fake_sb):
            res = db.enroll_student_to_subject(7, 10)

        self.assertEqual(res, [])
        self.assertEqual(len(fake_sb.tables), 1)

    def test_create_attendance_deduplicates_existing_session_logs(self):
        fake_sb = FakeSupabase([
            types.SimpleNamespace(data=[{"student_id": 1}]),
            types.SimpleNamespace(data=[{"student_id": 2, "subject_id": 10}]),
        ])
        logs = [
            {"student_id": 1, "subject_id": 10, "timestamp": "2026-09-01T10:00:00", "is_present": True},
            {"student_id": 2, "subject_id": 10, "timestamp": "2026-09-01T10:00:00", "is_present": False},
        ]

        with patch.object(db, "supabase", fake_sb):
            res = db.create_attendance(logs)

        self.assertEqual(len(res), 1)
        insert_calls = [c for c in fake_sb.query.calls if c[0] == "insert"]
        self.assertEqual(len(insert_calls), 1)
        self.assertEqual(insert_calls[0][1], [logs[1]])
