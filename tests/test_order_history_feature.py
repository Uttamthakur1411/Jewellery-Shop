import unittest
from pathlib import Path


class OrderHistoryFeatureTests(unittest.TestCase):
    def test_dashboard_template_has_order_history_and_refund_form(self):
        dashboard_template = Path("templates/dashboard.html").read_text(encoding="utf-8")
        self.assertIn("Order Details", dashboard_template)
        self.assertIn("Return / Refund", dashboard_template)

    def test_admin_template_has_order_history_and_delivery_address(self):
        admin_template = Path("templates/admin.html").read_text(encoding="utf-8")
        self.assertIn("Order History", admin_template)
        self.assertIn("Delivery Address", admin_template)

    def test_admin_update_status_route_exists(self):
        app_code = Path("app.py").read_text(encoding="utf-8")
        self.assertIn('@app.route("/admin/update_order_status/<int:order_id>"', app_code)


if __name__ == "__main__":
    unittest.main()
