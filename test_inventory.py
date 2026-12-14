import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal

import database
import inventory


class TestStockSmart(unittest.TestCase):

    # CREATE TEMPORARY TEST DATABASE

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_patch = patch.object(
            database,
            "DB_PATH",
            Path(self.temp_dir.name) / "test.db"
        )

        self.db_patch.start()

        self.addCleanup(self.temp_dir.cleanup)
        self.addCleanup(self.db_patch.stop)

        database.initialize_database()

    # FIND A PRODUCT

    def find_product(self, product_id):

        for product in database.get_products():

            if product["product_id"] == product_id:
                return product

        self.fail("Product not found.")

    # TEST 1: SAMPLE DATA

    def test_sample_data(self):

        self.assertEqual(
            len(database.get_products()),
            10
        )

    # TEST 2: HEALTHY STOCK

    def test_healthy_stock(self):

        product = self.find_product("1004")

        self.assertEqual(
            inventory.get_status(product),
            "Healthy"
        )

    # TEST 3: LOW STOCK

    def test_low_stock(self):

        product = self.find_product("1002")

        self.assertEqual(
            inventory.get_status(product),
            "Low Stock"
        )

    # TEST 4: OUT OF STOCK

    def test_out_of_stock(self):

        product = self.find_product("1003")

        self.assertEqual(
            inventory.get_status(product),
            "Out of Stock"
        )

    # TEST 5: RECOMMENDED PURCHASE

    def test_restock_quantity(self):

        product = self.find_product("1002")

        self.assertEqual(
            inventory.get_restock_quantity(product),
            21
        )

    # TEST 6: RESTOCKING COST

    def test_restock_cost(self):

        product = self.find_product("1002")

        self.assertAlmostEqual(
            inventory.get_restock_cost(product),
            262.50
        )

    # TEST 7: DASHBOARD CALCULATIONS

    def test_dashboard(self):

        result = inventory.get_dashboard()

        self.assertEqual(
            result["total_products"], 10
        )

        self.assertEqual(
            result["healthy_stock"], 5
        )

        self.assertEqual(
            result["low_stock"], 4
        )

        self.assertEqual(
            result["out_of_stock"], 1
        )

        self.assertAlmostEqual(
            result["inventory_value"], 197.75
        )

        self.assertAlmostEqual(
            result["restock_cost"], 565.75
        )

    # TEST 8: RECEIVE INVENTORY

    def test_receive_stock(self):

        inventory.update_stock("1002", 10)

        product = self.find_product("1002")

        self.assertEqual(
            product["quantity"], 14
        )

        self.assertEqual(
            inventory.get_status(product),
            "Healthy"
        )

    # TEST 9: SELL INVENTORY

    def test_sell_stock(self):

        inventory.update_stock("1005", -5)

        product = self.find_product("1005")

        self.assertEqual(
            product["quantity"], 3
        )

        self.assertEqual(
            inventory.get_status(product),
            "Low Stock"
        )

        self.assertAlmostEqual(
            inventory.get_restock_cost(product),
            90.00
        )

    # TEST 10: INSUFFICIENT INVENTORY

    def test_insufficient_inventory(self):

        with self.assertRaises(ValueError):

            inventory.update_stock("1002", -100)

        product = self.find_product("1002")

        self.assertEqual(
            product["quantity"], 4
        )

        self.assertEqual(
            len(database.get_transactions()), 0
        )

    # TEST 11: INVALID PRODUCT ID

    def test_missing_product(self):

        with self.assertRaises(ValueError):

            inventory.update_stock(
                "DOES_NOT_EXIST", 5
            )

    # TEST 12: BUDGET PLANNER

    def test_budget_planner(self):

        result = inventory.create_budget_plan("200")

        self.assertLessEqual(
            result["total_cost"],
            Decimal("200.00")
        )

        self.assertGreaterEqual(
            result["remaining_budget"],
            Decimal("0.00")
        )

        self.assertEqual(
            result["plan"][0]["name"],
            "Cup Lids"
        )

    # TEST 13: INVALID BUDGET

    def test_invalid_budget(self):

        with self.assertRaises(ValueError):

            inventory.create_budget_plan("-100")

    # TEST 14: TRANSACTION HISTORY

    def test_transaction_history(self):

        inventory.update_stock("1002", 10)

        transactions = database.get_transactions()

        self.assertEqual(
            len(transactions), 1
        )

        self.assertEqual(
            transactions[0]["quantity_change"],
            10
        )

        self.assertEqual(
            transactions[0]["new_quantity"],
            14
        )

    # TEST 15: DATA PERSISTENCE

    def test_data_persistence(self):

        inventory.update_stock("1002", 10)

        database.initialize_database()

        product = self.find_product("1002")

        self.assertEqual(
            product["quantity"], 14
        )

        self.assertEqual(
            len(database.get_products()), 10
        )

    # TEST 16: CSV EXPORT

    def test_csv_export(self):

        filename = (
            Path(self.temp_dir.name) / "report.csv"
        )

        inventory.export_restock_report(filename)

        self.assertTrue(filename.exists())

        contents = filename.read_text(
            encoding="utf-8"
        )

        self.assertIn("Coffee Beans", contents)
        self.assertIn("Cup Lids", contents)
        self.assertNotIn("Napkins", contents)

    # TEST 17: PRODUCT FILTERING

    def test_filter_products(self):

        products = inventory.filter_products(
            "Out of Stock"
        )

        self.assertEqual(len(products), 1)

        self.assertEqual(
            products[0]["name"],
            "Cup Lids"
        )

    # TEST 18: PRODUCT SEARCH

    def test_search_products(self):

        products = inventory.filter_products(
            "All", "Coffee"
        )

        self.assertEqual(len(products), 2)


# RUN ALL AUTOMATED TESTS

if __name__ == "__main__":

    unittest.main(verbosity=2)
