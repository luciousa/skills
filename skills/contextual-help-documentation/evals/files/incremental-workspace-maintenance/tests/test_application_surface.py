from src.routes import ROUTES
from src.views import VIEWS


def test_routes_and_views_remain_aligned():
    assert set(ROUTES) == set(VIEWS)


def test_legacy_routes_are_not_current_routes():
    assert "/home" not in ROUTES.values()
    assert "/settings/preferences" not in ROUTES.values()
