import os
import sys

sys.path.insert(0, os.getcwd())
import app as app_module
from app import app

class FakeCursor:
    def __init__(self):
        self._rows = []
        self.query = ''

    def execute(self, query, params=None):
        self.query = query
        if 'SELECT * FROM products' in query:
            self._rows = [{'product_id': 1, 'product_name': 'Ring', 'price': 5000, 'category': 'Rings', 'stock': 2}]
        elif 'COUNT(*) AS total_requests' in query:
            self._rows = [{'total_requests': 0, 'pending_requests': 0, 'scheduled_requests': 0, 'completed_requests': 0, 'rejected_requests': 0}]
        elif 'COUNT(*) AS total_orders' in query:
            self._rows = [{'total_orders': 1}]
        elif 'COUNT(*) AS total_users' in query:
            self._rows = [{'total_users': 1}]
        elif 'COUNT(*) AS total_products' in query:
            self._rows = [{'total_products': 1}]
        elif 'FROM return_requests' in query:
            self._rows = []
        elif 'FROM users' in query:
            self._rows = [{'id': 1, 'full_name': 'Asha', 'email': 'asha@example.com', 'mobile': '9999999999', 'password': 'pbkdf2_sha256$', 'created_at': '2024-01-01', 'last_seen': '2024-01-02', 'last_login_at': '2024-01-02', 'login_count': 2, 'last_login_device': 'Chrome on Windows', 'last_login_ip': '127.0.0.1'}]
        elif 'FROM password_change_requests' in query:
            self._rows = []
        elif 'FROM orders' in query:
            self._rows = [{'order_id': 1001, 'order_number': 'RJ-20260713-ABC123', 'shipping_name': 'Asha', 'phone': '9999999999', 'email': 'asha@example.com', 'address': '123 Main Street', 'city': 'Lucknow', 'pincode': '226001', 'total_amount': 5000.0, 'payment_method': 'COD', 'status': 'Confirmed', 'created_at': '2026-07-13 10:00:00', 'items_summary': 'Ring x1'}]
        elif 'order_items' in query and 'GROUP BY' in query:
            self._rows = [{'product_name': 'Ring', 'sold': 8}]
        elif 'stock' in query and 'products' in query:
            self._rows = [{'product_id': 1, 'product_name': 'Ring', 'stock': 2, 'price': 5000}]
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

app_module.get_connection = lambda: FakeConnection()
app_module.ensure_products_columns = lambda: True
app_module.ensure_return_requests_table = lambda: True
app_module.ensure_users_columns = lambda: True
app_module.ensure_password_change_requests_table = lambda: True
app_module.ensure_order_tables = lambda: True

client = app.test_client()
with client.session_transaction() as sess:
    sess['is_admin'] = True
resp = client.get('/admin')
body = resp.get_data(as_text=True)
print(resp.status_code)
print('Recent Orders' in body)
print('Delivery Address' in body)
print('RJ-20260713-ABC123' in body)
print('123 Main Street' in body)
