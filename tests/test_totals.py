import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import calculate_totals, get_pickup_status_display, get_login_activity_records, send_otp_message


def test_no_coupon_keeps_original_total():
    subtotal, gst, discount, grand_total = calculate_totals(1000, None)
    assert subtotal == 1000
    assert gst == 30
    assert discount == 0
    assert grand_total == 1030


def test_royal_coupon_applies_discount():
    subtotal, gst, discount, grand_total = calculate_totals(1000, 'ROYAL10')
    assert subtotal == 1000
    assert gst == 30
    assert discount == 100
    assert grand_total == 930


def test_pickup_status_display_uses_friendly_labels():
    label, badge = get_pickup_status_display('pickup_scheduled')
    assert label == 'Pickup Scheduled'
    assert badge == 'warning'


def test_otp_message_falls_back_to_local_preview(monkeypatch):
    monkeypatch.setattr('app.EMAIL_ADDRESS', 'your-email@gmail.com')
    monkeypatch.setattr('app.EMAIL_PASSWORD', 'your-gmail-app-password')

    sent = send_otp_message('demo@example.com', '123456', 'login')

    assert sent is True


def test_login_activity_records_fall_back_to_empty_list_when_query_fails():
    class DummyCursor:
        def execute(self, *args, **kwargs):
            raise Exception("missing table")

        def fetchall(self):
            return []

    assert get_login_activity_records(DummyCursor()) == []
