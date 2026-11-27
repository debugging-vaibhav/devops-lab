import unittest
from src.inventory import get_stock, add_stock, INVENTORY

class InventoryUnitTests(unittest.TestCase):
    def setUp(self):
        self.original = INVENTORY.copy()
    def tearDown(self):
        INVENTORY.clear(); INVENTORY.update(self.original)
    def test_get_existing_stock(self):
        self.assertEqual(get_stock("router"), 5)
    def test_get_is_case_insensitive(self):
        self.assertEqual(get_stock(" ROUTER "), 5)
    def test_unknown_item_raises(self):
        with self.assertRaises(KeyError): get_stock("modem")
    def test_add_stock_updates_quantity(self):
        self.assertEqual(add_stock("router", 2), 7)
    def test_reject_zero_quantity(self):
        with self.assertRaises(ValueError): add_stock("router", 0)
    def test_reject_non_integer_quantity(self):
        with self.assertRaises(ValueError): add_stock("router", 1.5)

if __name__ == "__main__": unittest.main()
