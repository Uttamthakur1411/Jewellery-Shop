import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import app as app_module
from app import app


class FakeCursor:
    def __init__(self):
        self._rows = []
        self.query = ""

    def execute(self, query, params=None):
        self.query = query
        if "SELECT * FROM products" in query:
            self._rows = [{"product_id": 1, "product_name": "Ring", "price": 5000, "category": "Rings"}]
        elif "COUNT(*) AS total_requests" in query:
            self._rows = [{"total_requests": 0, "pending_requests": 0, "scheduled_requests": 0, "completed_requests": 0, "rejected_requests": 0}]
        elif "FROM return_requests" in query:
            self._rows = []
        elif "FROM users" in query:
            self._rows = [{"id": 1, "full_name": "Asha", "email": "asha@example.com", "mobile": "9999999999", "password": "pbkdf2_sha256$", "created_at": "2024-01-01", "last_seen": "2024-01-02", "last_login_at": "2024-01-02", "login_count": 2, "last_login_device": "Chrome on Windows", "last_login_ip": "127.0.0.1"}]
        elif "FROM password_change_requests" in query:
            self._rows = []
        else:
            self._rows = []

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return self._rows

    def close(self):
        return None


class FakeConnection:
    def cursor(self):
        return FakeCursor()

    def commit(self):
        return None

    def close(self):
        return None


def test_admin_analytics_page_renders_premium_sections():
    client = app.test_client()
    with client.session_transaction() as sess:
        sess['is_admin'] = True

    response = client.get('/admin/analytics')
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Admin Analytics' in body
    assert 'Luxury Packaging Preview' in body


def test_category_page_shows_products_section():
    client = app.test_client()
    response = client.get('/category')
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Shop by Category' in body
    assert 'Featured Jewellery' in body


def test_admin_dashboard_shows_customer_activity_details(monkeypatch):
    monkeypatch.setattr(app_module, 'get_connection', lambda: FakeConnection())
    monkeypatch.setattr(app_module, 'ensure_products_columns', lambda: True)
    monkeypatch.setattr(app_module, 'ensure_return_requests_table', lambda: True)
    monkeypatch.setattr(app_module, 'ensure_users_columns', lambda: True)
    monkeypatch.setattr(app_module, 'ensure_password_change_requests_table', lambda: True)

    client = app.test_client()
    with client.session_transaction() as sess:
        sess['is_admin'] = True

    response = client.get('/admin')
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Customer Activity' in body
    assert 'asha@example.com' in body
    assert 'Chrome on Windows' in body
