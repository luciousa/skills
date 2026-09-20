from src.server import Order, create_order


def test_create_order(tmp_path):
    order_id = create_order(Order("Grace", 9.25), str(tmp_path / "orders.db"))
    assert order_id == 1
