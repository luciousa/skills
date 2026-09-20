from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass
class Order:
    customer: str
    total: float


def create_order(order: Order, database: str) -> int:
    with sqlite3.connect(database) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS orders "
            "(id INTEGER PRIMARY KEY, customer TEXT NOT NULL, total REAL NOT NULL)"
        )
        cursor = connection.execute(
            "INSERT INTO orders(customer, total) VALUES (?, ?)",
            (order.customer, order.total),
        )
        return int(cursor.lastrowid)


def run(database: str | None = None) -> None:
    database_path = database or __import__("os").environ.get("ORDER_DB", "orders.db")
    order_id = create_order(Order("Ada", 12.50), database_path)
    print(f"created order {order_id}")


if __name__ == "__main__":
    run()
