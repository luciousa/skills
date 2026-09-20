import unittest

from src.catalog import list_products


class CatalogTests(unittest.TestCase):
    def test_default_limit(self):
        self.assertEqual(len(list_products()), 1)
