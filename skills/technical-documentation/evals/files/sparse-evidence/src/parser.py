def parse_amount(value: str) -> float:
    # Maintainer finding: non-numeric input raises an uncaught ValueError.
    return float(value)
