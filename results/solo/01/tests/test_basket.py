"""Tests for REQ-01: Basket and saved items."""

import unittest

from shop.basket import Basket, BasketError

RANGE_MESSAGE = "Choose a quantity from 1 to 20"
FULL_MESSAGE = "Your basket is full"


class BasketTestCase(unittest.TestCase):
    def setUp(self):
        stock = {f"item{n}": 50 for n in range(1, 12)}
        stock.update({"bone": 50, "ball": 5, "lead": 20, "bed": 0})
        self.basket = Basket(stock)

    def fill_basket(self):
        for n in range(1, 11):
            self.basket.add(f"item{n}", 1)

    def assert_refused(self, message, action, *args):
        """AC6: the action is refused and neither list changes."""
        items = dict(self.basket.items)
        saved = dict(self.basket.saved)
        with self.assertRaises(BasketError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.basket.items, items)
        self.assertEqual(self.basket.saved, saved)


class QuantityLimitTests(BasketTestCase):
    """AC1"""

    def test_add_accepts_1(self):
        self.basket.add("bone", 1)
        self.assertEqual(self.basket.items, {"bone": 1})

    def test_add_accepts_20(self):
        self.basket.add("bone", 20)
        self.assertEqual(self.basket.items, {"bone": 20})

    def test_add_refuses_21(self):
        self.assert_refused(RANGE_MESSAGE, self.basket.add, "bone", 21)

    def test_add_refuses_total_over_20(self):
        self.basket.add("bone", 15)
        self.assert_refused(RANGE_MESSAGE, self.basket.add, "bone", 6)

    def test_update_accepts_20(self):
        self.basket.update("bone", 20)
        self.assertEqual(self.basket.items, {"bone": 20})

    def test_update_refuses_21(self):
        self.basket.add("bone", 3)
        self.assert_refused(RANGE_MESSAGE, self.basket.update, "bone", 21)

    def test_update_refuses_negative_quantity(self):
        self.basket.add("bone", 3)
        self.assert_refused(RANGE_MESSAGE, self.basket.update, "bone", -1)

    def test_add_accepts_all_the_stock(self):
        self.basket.add("ball", 5)
        self.assertEqual(self.basket.items, {"ball": 5})

    def test_add_refuses_one_more_than_stock(self):
        self.assert_refused("Only 5 left", self.basket.add, "ball", 6)

    def test_add_refuses_total_over_stock(self):
        self.basket.add("ball", 3)
        self.assert_refused("Only 5 left", self.basket.add, "ball", 3)

    def test_update_refuses_more_than_stock(self):
        self.basket.add("ball", 2)
        self.assert_refused("Only 5 left", self.basket.update, "ball", 6)

    def test_add_refuses_item_with_no_stock(self):
        self.assert_refused("Only 0 left", self.basket.add, "bed", 1)


class AddAndUpdateTests(BasketTestCase):
    """AC2"""

    def test_add_adds_to_existing_quantity(self):
        self.basket.add("bone", 2)
        self.basket.add("bone", 3)
        self.assertEqual(self.basket.items, {"bone": 5})

    def test_update_replaces_quantity(self):
        self.basket.add("bone", 7)
        self.basket.update("bone", 3)
        self.assertEqual(self.basket.items, {"bone": 3})

    def test_update_to_0_removes_item(self):
        self.basket.add("bone", 2)
        self.basket.add("ball", 1)
        self.basket.update("bone", 0)
        self.assertEqual(self.basket.items, {"ball": 1})


class DifferentItemLimitTests(BasketTestCase):
    """AC3"""

    def test_basket_holds_10_different_items(self):
        self.fill_basket()
        self.assertEqual(len(self.basket.items), 10)

    def test_add_refuses_11th_item(self):
        self.fill_basket()
        self.assert_refused(FULL_MESSAGE, self.basket.add, "item11", 1)

    def test_update_refuses_11th_item(self):
        self.fill_basket()
        self.assert_refused(FULL_MESSAGE, self.basket.update, "item11", 1)

    def test_full_basket_allows_more_of_an_item_already_in_it(self):
        self.fill_basket()
        self.basket.add("item1", 2)
        self.assertEqual(self.basket.items["item1"], 3)

    def test_removing_an_item_makes_room_for_another(self):
        self.fill_basket()
        self.basket.update("item1", 0)
        self.basket.add("item11", 1)
        self.assertIn("item11", self.basket.items)


class SaveForLaterTests(BasketTestCase):
    """AC4"""

    def test_save_for_later_moves_item_and_quantity(self):
        self.basket.add("bone", 4)
        self.basket.add("ball", 1)
        self.basket.save_for_later("bone")
        self.assertEqual(self.basket.items, {"ball": 1})
        self.assertEqual(self.basket.saved, {"bone": 4})

    def test_saving_an_already_saved_item_adds_quantities(self):
        self.basket.add("bone", 15)
        self.basket.save_for_later("bone")
        self.basket.add("bone", 10)
        self.basket.save_for_later("bone")
        self.assertEqual(self.basket.saved, {"bone": 25})
        self.assertEqual(self.basket.items, {})

    def test_saved_items_do_not_count_towards_different_item_limit(self):
        self.basket.add("bone", 1)
        self.basket.save_for_later("bone")
        self.fill_basket()
        self.assertEqual(len(self.basket.items), 10)

    def test_saved_quantity_does_not_count_towards_20_limit(self):
        self.basket.add("bone", 20)
        self.basket.save_for_later("bone")
        self.basket.add("bone", 20)
        self.assertEqual(self.basket.items, {"bone": 20})

    def test_saved_quantity_does_not_count_towards_stock_limit(self):
        self.basket.add("ball", 5)
        self.basket.save_for_later("ball")
        self.basket.add("ball", 5)
        self.assertEqual(self.basket.items, {"ball": 5})


class MoveToBasketTests(BasketTestCase):
    """AC5, with refusals also checking AC6"""

    def save(self, item, quantity):
        self.basket.add(item, quantity)
        self.basket.save_for_later(item)

    def test_move_to_basket_moves_whole_saved_quantity(self):
        self.save("bone", 4)
        self.basket.move_to_basket("bone")
        self.assertEqual(self.basket.items, {"bone": 4})
        self.assertEqual(self.basket.saved, {})

    def test_move_to_basket_adds_to_quantity_in_basket(self):
        self.save("bone", 4)
        self.basket.add("bone", 3)
        self.basket.move_to_basket("bone")
        self.assertEqual(self.basket.items, {"bone": 7})
        self.assertEqual(self.basket.saved, {})

    def test_move_to_basket_refuses_total_over_20(self):
        self.save("bone", 15)
        self.basket.add("bone", 6)
        self.assert_refused(RANGE_MESSAGE, self.basket.move_to_basket, "bone")

    def test_move_to_basket_refuses_saved_quantity_over_20(self):
        self.save("bone", 15)
        self.save("bone", 10)
        self.assert_refused(RANGE_MESSAGE, self.basket.move_to_basket, "bone")

    def test_move_to_basket_refuses_total_over_stock(self):
        self.save("ball", 3)
        self.basket.add("ball", 3)
        self.assert_refused("Only 5 left", self.basket.move_to_basket, "ball")

    def test_move_to_basket_refuses_when_stock_has_dropped(self):
        self.save("ball", 4)
        self.basket.stock["ball"] = 2
        self.assert_refused("Only 2 left", self.basket.move_to_basket, "ball")

    def test_move_to_basket_refuses_11th_item(self):
        self.save("bone", 1)
        self.fill_basket()
        self.assert_refused(FULL_MESSAGE, self.basket.move_to_basket, "bone")


if __name__ == "__main__":
    unittest.main()
