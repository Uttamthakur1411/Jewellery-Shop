import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import validate_checkout_submission


def test_checkout_requires_billing_fields():
    errors = validate_checkout_submission({
        "name": "",
        "phone": "",
        "address": "",
        "city": "",
        "pincode": "",
        "payment": "COD",
    })

    assert "name" in errors
    assert "phone" in errors
    assert "address" in errors
    assert "city" in errors
    assert "pincode" in errors


def test_upi_requires_upi_id_and_reference():
    errors = validate_checkout_submission({
        "name": "Asha",
        "phone": "9876543210",
        "address": "123 Main Road",
        "city": "Lucknow",
        "pincode": "226001",
        "payment": "UPI",
        "upi_id": "",
        "payment_reference": "",
    })

    assert "upi_id" in errors
    assert "payment_reference" in errors


def test_valid_upi_submission_passes_validation():
    errors = validate_checkout_submission({
        "name": "Asha",
        "phone": "9876543210",
        "address": "123 Main Road",
        "city": "Lucknow",
        "pincode": "226001",
        "payment": "UPI",
        "upi_id": "asharoyal@okicici",
        "payment_reference": "TXN123456",
    })

    assert errors == {}
