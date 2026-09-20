from src.permissions import can_access
from src.routes import ROUTES
from src.views import VIEWS


def test_every_route_has_a_view_definition():
    assert set(ROUTES) == set(VIEWS)


def test_only_administrators_can_manage_billing():
    assert not can_access("member", "billing:manage")
    assert can_access("administrator", "billing:manage")
