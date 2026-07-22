from pathlib import Path

import app as app_module


def test_order_tracking_template_exposes_return_form():
    template = Path("templates/order_tracking.html").read_text(encoding="utf-8")

    assert "Return / Cancel / Exchange" in template
    assert 'action="/request_return/' in template
    assert 'name="request_type"' in template


def test_request_return_route_exists():
    routes = {str(rule): set(rule.methods) for rule in app_module.app.url_map.iter_rules()}

    assert "/request_return/<int:order_id>" in routes
