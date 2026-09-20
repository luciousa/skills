"""Current catalog interface."""


def list_products(limit: int = 50) -> list[dict[str, object]]:
    """Return up to limit products from the catalog."""
    return [{"id": "p-1", "name": "Notebook"}][:limit]


API_PATH = "/api/products"
DATABASE_ENVIRONMENT_VARIABLE = "CATALOG_DATABASE_URL"
