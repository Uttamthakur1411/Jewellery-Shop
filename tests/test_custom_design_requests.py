import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import app
from app import build_custom_design_request_data, save_uploaded_file


class DummyUploadedFile:
    def __init__(self, filename, content):
        self.filename = filename
        self.content = content

    def save(self, path):
        Path(path).write_bytes(self.content)


def test_build_custom_design_request_data_normalizes_budget_and_notes():
    data = build_custom_design_request_data(
        {
            "customer_name": "Asha",
            "customer_email": "asha@example.com",
            "customer_phone": "9876543210",
            "budget": "15000",
            "design_notes": "Need a slim ring",
        },
        {},
    )

    assert data["customer_name"] == "Asha"
    assert data["budget"] == 15000.0
    assert data["design_notes"] == "Need a slim ring"


def test_save_uploaded_file_preserves_extension_and_creates_folder(tmp_path):
    upload_dir = tmp_path / "uploads" / "custom_designs"
    dummy = DummyUploadedFile("Sketch.jpg", b"image-bytes")

    saved_path = save_uploaded_file(dummy, str(upload_dir), "sketch")

    assert saved_path.endswith(".jpg")
    assert os.path.exists(os.path.join(str(upload_dir), os.path.basename(saved_path)))


def test_ensure_custom_design_requests_table_adds_missing_user_id_column(monkeypatch):
    executed_queries = []

    class FakeCursor:
        def __init__(self):
            self._columns = [
                {"Field": "id"},
                {"Field": "description"},
            ]

        def execute(self, query, params=None):
            executed_queries.append((query, params))
            if query.startswith("SHOW COLUMNS"):
                return None
            return None

        def fetchall(self):
            return self._columns

    class FakeConnection:
        def cursor(self):
            return FakeCursor()

        def commit(self):
            return None

        def close(self):
            return None

    monkeypatch.setattr(app, "get_connection", lambda: FakeConnection())

    app.ensure_custom_design_requests_table()

    assert any("ADD COLUMN user_id" in query for query, _ in executed_queries)
