import types
import unittest
from unittest.mock import patch

from tests.helpers import FakeSupabase, ensure_supabase_stub

ensure_supabase_stub()

import src.database.db as db  # noqa: E402
import src.screens.teacher_screen as teacher_screen  # noqa: E402


class TestTeacherAuth(unittest.TestCase):
    def test_normalize_username(self):
        self.assertEqual(db.normalize_username("  AnanyaRoy "), "ananyaroy")
        self.assertEqual(db.normalize_username(None), "")

    def test_teacher_login_strips_password_hash_and_normalizes_username(self):
        hashed = db.hash_pass("secret123")
        fake_sb = FakeSupabase([
            types.SimpleNamespace(
                data=[{"teacher_id": 42, "username": "amitabh", "name": "Amitabh", "password": hashed}]
            )
        ])
        with patch.object(db, "supabase", fake_sb):
            teacher = db.teacher_login("  Amitabh ", "secret123")

        self.assertEqual(teacher, {"teacher_id": 42, "username": "amitabh", "name": "Amitabh"})
        self.assertNotIn("password", teacher)
        self.assertIn(("eq", "username", "amitabh"), fake_sb.query.calls)

    def test_teacher_login_wrong_password_returns_none(self):
        hashed = db.hash_pass("secret123")
        fake_sb = FakeSupabase([
            types.SimpleNamespace(
                data=[{"teacher_id": 42, "username": "amitabh", "name": "Amitabh", "password": hashed}]
            )
        ])
        with patch.object(db, "supabase", fake_sb):
            self.assertIsNone(db.teacher_login("amitabh", "wrongpass"))

    def test_teacher_login_supports_legacy_mixed_case_username_in_db(self):
        hashed = db.hash_pass("secret123")
        fake_sb = FakeSupabase([
            types.SimpleNamespace(data=[]),
            types.SimpleNamespace(
                data=[{"teacher_id": 42, "username": "Amitabh", "name": "Amitabh", "password": hashed}]
            ),
        ])
        with patch.object(db, "supabase", fake_sb):
            teacher = db.teacher_login("Amitabh", "secret123")

        self.assertEqual(teacher, {"teacher_id": 42, "username": "Amitabh", "name": "Amitabh"})
        self.assertIn(("ilike", "username", "amitabh"), fake_sb.query.calls)

    def test_login_teacher_sets_session_state_on_success(self):
        fake_state = types.SimpleNamespace()
        with patch.object(teacher_screen, "teacher_login", return_value={"teacher_id": 1, "name": "Amitabh"}) as mock_login:
            with patch.object(teacher_screen.st, "session_state", fake_state):
                ok = teacher_screen.login_teacher("  amitabh ", "secret123")

        self.assertTrue(ok)
        mock_login.assert_called_once_with("amitabh", "secret123")
        self.assertEqual(fake_state.user_role, "teacher")
        self.assertTrue(fake_state.is_logged_in)
        self.assertEqual(fake_state.teacher_data, {"teacher_id": 1, "name": "Amitabh"})

    def test_register_teacher_validation(self):
        ok, msg = teacher_screen.register_teacher("", "Amitabh", "secret123", "secret123")
        self.assertFalse(ok)
        self.assertEqual(msg, "All Fields are required!")

        ok, msg = teacher_screen.register_teacher("ab", "Amitabh", "secret123", "secret123")
        self.assertFalse(ok)
        self.assertIn("at least 3 characters", msg)

        ok, msg = teacher_screen.register_teacher("bad user", "Amitabh", "secret123", "secret123")
        self.assertFalse(ok)
        self.assertIn("no spaces", msg)

        ok, msg = teacher_screen.register_teacher("amitabh", "Amitabh", "12345", "12345")
        self.assertFalse(ok)
        self.assertIn("at least 6 characters", msg)

        with patch.object(teacher_screen, "check_teacher_exists", return_value=True):
            ok, msg = teacher_screen.register_teacher("  Amitabh ", "Amitabh", "secret123", "secret123")
        self.assertFalse(ok)
        self.assertEqual(msg, "Username already taken")

        with patch.object(teacher_screen, "check_teacher_exists", return_value=False):
            ok, msg = teacher_screen.register_teacher("amitabh", "Amitabh", "secret123", "mismatch")
        self.assertFalse(ok)
        self.assertEqual(msg, "Password doesn't match")

    def test_register_teacher_normalizes_and_creates(self):
        with patch.object(teacher_screen, "check_teacher_exists", return_value=False) as mock_exists:
            with patch.object(teacher_screen, "create_teacher") as mock_create:
                ok, msg = teacher_screen.register_teacher("  Amitabh ", " Amitabh Bachchan ", "secret123", "secret123")

        self.assertTrue(ok)
        mock_exists.assert_called_once_with("amitabh")
        mock_create.assert_called_once_with("amitabh", "secret123", "Amitabh Bachchan")
