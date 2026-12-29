"""Shared test helpers to stub external config before importing app modules."""

import sys
import types


def ensure_supabase_stub():
    """Register a stub src.database.config module so tests run without st.secrets."""
    if "src.database.config" not in sys.modules:
        stub = types.ModuleType("src.database.config")
        stub.supabase = types.SimpleNamespace(table=lambda name: None)
        sys.modules["src.database.config"] = stub
    return sys.modules["src.database.config"]


class FakeQuery:
    """Minimal fluent Supabase query builder stub for unit tests."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def _next(self):
        return self._responses.pop(0) if self._responses else types.SimpleNamespace(data=[])

    def select(self, *args, **kwargs):
        self.calls.append(("select", args, kwargs))
        return self

    def insert(self, payload):
        self.calls.append(("insert", payload))
        return self

    def delete(self):
        self.calls.append(("delete",))
        return self

    def eq(self, col, val):
        self.calls.append(("eq", col, val))
        return self

    def ilike(self, col, pattern):
        self.calls.append(("ilike", col, pattern))
        return self

    def execute(self):
        return self._next()


class FakeSupabase:
    """Fake Supabase client routing table() calls to queued FakeQuery objects."""

    def __init__(self, responses):
        self.query = FakeQuery(responses)
        self.tables = []

    def table(self, name):
        self.tables.append(name)
        return self.query
