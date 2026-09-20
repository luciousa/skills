from src.navigation import NAVIGATION
from src.routes import ROUTES
from src.views import VIEWS


def test_navigation_only_exposes_observable_pages():
    assert NAVIGATION == ["sign_in", "reports"]
    assert set(NAVIGATION) == set(VIEWS)


def test_billing_is_discoverable_but_has_no_view_evidence():
    assert "billing" in ROUTES
    assert "billing" not in VIEWS
