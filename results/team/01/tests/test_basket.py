"""Tests for REQ-01: Basket and saved items."""
import unittest

from shop.basket import Basket, BasketError

RANGE_MESSAGE = "Choose a quantity from 1 to 20"
FULL_MESSAGE = "Your basket is full"


class BasketTestCase(unittest.TestCase):
    def setUp(self):
        stock = {f"item{n}": 50 for n in range(12)}
        stock.update({"food": 50, "toy": 5, "gone": 0})
        self.basket = Basket(stock)

    def assertRefused(self, message, action, *args):
        """The action shows the message and changes neither list (AC6)."""
        items = dict(self.basket.items)
        saved = dict(self.basket.saved)
        with self.assertRaises(BasketError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.basket.items, items)
        self.assertEqual(self.basket.saved, saved)

    def fill_basket(self):
        for n in range(10):
            self.basket.add(f"item{n}", 1)


class QuantityLimitTests(BasketTestCase):
    """AC1."""

    def test_add_accepts_one(self):
        self.basket.add("food", 1)
        self.assertEqual(self.basket.items, {"food": 1})

    def test_add_accepts_twenty(self):
        self.basket.add("food", 20)
        self.assertEqual(self.basket.items, {"food": 20})

    def test_add_refuses_twenty_one(self):
        self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", 21)

    def test_add_refuses_zero(self):
        self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", 0)

    def test_add_refuses_zero_for_item_already_there(self):
        self.basket.add("food", 5)
        self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", 0)

    def test_update_accepts_one(self):
        self.basket.add("food", 5)
        self.basket.update("food", 1)
        self.assertEqual(self.basket.items, {"food": 1})

    def test_update_accepts_twenty(self):
        self.basket.add("food", 5)
        self.basket.update("food", 20)
        self.assertEqual(self.basket.items, {"food": 20})

    def test_update_accepts_all_of_the_stock(self):
        self.basket.add("toy", 2)
        self.basket.update("toy", 5)
        self.assertEqual(self.basket.items, {"toy": 5})

    def test_add_refuses_negative_quantity_for_item_already_there(self):
        self.basket.add("food", 5)
        self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", -1)

    def test_add_refuses_total_over_twenty(self):
        self.basket.add("food", 15)
        self.assertRefused(RANGE_MESSAGE, self.basket.add, "food", 6)

    def test_update_refuses_twenty_one(self):
        self.basket.add("food", 2)
        self.assertRefused(RANGE_MESSAGE, self.basket.update, "food", 21)

    def test_update_refuses_negative_quantity(self):
        self.basket.add("food", 2)
        self.assertRefused(RANGE_MESSAGE, self.basket.update, "food", -1)

    def test_add_accepts_all_of_the_stock(self):
        self.basket.add("toy", 5)
        self.assertEqual(self.basket.items, {"toy": 5})

    def test_add_refuses_more_than_stock(self):
        self.assertRefused("Only 5 left", self.basket.add, "toy", 6)

    def test_add_refuses_total_over_stock(self):
        self.basket.add("toy", 3)
        self.assertRefused("Only 5 left", self.basket.add, "toy", 3)

    def test_update_refuses_more_than_stock(self):
        self.basket.add("toy", 2)
        self.assertRefused("Only 5 left", self.basket.update, "toy", 6)

    def test_out_of_stock_item_shows_only_zero_left(self):
        self.assertRefused("Only 0 left", self.basket.add, "gone", 1)


class AddAndUpdateTests(BasketTestCase):
    """AC2."""

    def test_add_adds_to_quantity_already_there(self):
        self.basket.add("food", 3)
        self.basket.add("food", 4)
        self.assertEqual(self.basket.items, {"food": 7})

    def test_update_replaces_quantity(self):
        self.basket.add("food", 8)
        self.basket.update("food", 3)
        self.assertEqual(self.basket.items, {"food": 3})

    def test_update_to_zero_removes_only_that_item(self):
        self.basket.add("food", 3)
        self.basket.add("toy", 1)
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {"toy": 1})

    def test_update_to_zero_keeps_saved_copy_of_same_item(self):
        self.basket.add("food", 4)
        self.basket.save_for_later("food")
        self.basket.add("food", 2)
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {})
        self.assertEqual(self.basket.saved, {"food": 4})

    def test_update_absent_item_to_zero_does_nothing(self):
        self.basket.add("toy", 1)
        self.basket.add("item0", 2)
        self.basket.save_for_later("item0")
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {"toy": 1})
        self.assertEqual(self.basket.saved, {"item0": 2})


class DifferentItemLimitTests(BasketTestCase):
    """AC3."""

    def test_basket_holds_ten_different_items(self):
        self.fill_basket()
        self.assertEqual(len(self.basket.items), 10)

    def test_eleventh_item_is_refused(self):
        self.fill_basket()
        self.assertRefused(FULL_MESSAGE, self.basket.add, "item10", 1)

    def test_limit_counts_different_items_not_units(self):
        self.basket.add("food", 20)
        self.basket.add("toy", 1)
        self.assertEqual(self.basket.items, {"food": 20, "toy": 1})

    def test_update_cannot_add_eleventh_item(self):
        self.fill_basket()
        self.assertRefused(FULL_MESSAGE, self.basket.update, "item10", 1)

    def test_full_basket_allows_adding_to_item_already_there(self):
        self.fill_basket()
        self.basket.add("item0", 2)
        self.assertEqual(self.basket.items["item0"], 3)

    def test_full_basket_allows_updating_item_already_there(self):
        self.fill_basket()
        self.basket.update("item0", 4)
        self.assertEqual(self.basket.items["item0"], 4)

    def test_removing_an_item_makes_room_for_another(self):
        self.fill_basket()
        self.basket.update("item0", 0)
        self.basket.add("item10", 1)
        self.assertIn("item10", self.basket.items)
        self.assertEqual(len(self.basket.items), 10)


class SaveForLaterTests(BasketTestCase):
    """AC4."""

    def test_save_moves_item_and_quantity_to_saved_list(self):
        self.basket.add("food", 4)
        self.basket.add("toy", 1)
        self.basket.save_for_later("food")
        self.assertEqual(self.basket.items, {"toy": 1})
        self.assertEqual(self.basket.saved, {"food": 4})

    def test_saving_an_already_saved_item_adds_quantities(self):
        self.basket.add("food", 4)
        self.basket.save_for_later("food")
        self.basket.add("food", 3)
        self.basket.save_for_later("food")
        self.assertEqual(self.basket.items, {})
        self.assertEqual(self.basket.saved, {"food": 7})

    def test_saved_quantity_may_exceed_twenty_and_stock(self):
        for item, quantity in (("food", 20), ("toy", 5)):
            for _ in range(2):
                self.basket.add(item, quantity)
                self.basket.save_for_later(item)
        self.assertEqual(self.basket.saved, {"food": 40, "toy": 10})

    def test_saved_quantity_does_not_count_towards_quantity_limit(self):
        self.basket.add("food", 20)
        self.basket.save_for_later("food")
        self.basket.add("food", 20)
        self.assertEqual(self.basket.items, {"food": 20})

    def test_saved_items_do_not_count_towards_different_item_limit(self):
        self.basket.add("food", 1)
        self.basket.save_for_later("food")
        self.fill_basket()
        self.assertEqual(len(self.basket.items), 10)

    def test_saved_list_holds_more_than_ten_different_items(self):
        for n in range(11):
            self.basket.add(f"item{n}", 1)
            self.basket.save_for_later(f"item{n}")
        self.assertEqual(len(self.basket.saved), 11)


class MoveToBasketTests(BasketTestCase):
    """AC5, with refusals also covering AC6."""

    def save(self, item, quantity):
        self.basket.add(item, quantity)
        self.basket.save_for_later(item)

    def test_move_returns_whole_saved_quantity(self):
        self.save("food", 6)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 6})
        self.assertEqual(self.basket.saved, {})

    def test_move_leaves_other_saved_items_in_place(self):
        self.save("food", 6)
        self.save("toy", 2)
        self.save("item0", 3)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 6})
        self.assertEqual(self.basket.saved, {"toy": 2, "item0": 3})

    def test_move_refuses_saved_quantity_over_twenty(self):
        self.save("food", 15)
        self.save("food", 15)
        self.assertRefused(RANGE_MESSAGE, self.basket.move_to_basket, "food")

    def test_move_adds_to_quantity_already_in_basket(self):
        self.save("food", 6)
        self.basket.add("food", 2)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 8})
        self.assertEqual(self.basket.saved, {})

    def test_move_refuses_total_over_twenty(self):
        self.save("food", 15)
        self.basket.add("food", 6)
        self.assertRefused(RANGE_MESSAGE, self.basket.move_to_basket, "food")

    def test_move_refuses_total_over_stock(self):
        self.save("toy", 3)
        self.basket.add("toy", 3)
        self.assertRefused("Only 5 left", self.basket.move_to_basket, "toy")

    def test_move_refuses_when_stock_has_dropped(self):
        self.save("toy", 4)
        self.basket.stock["toy"] = 2
        self.assertRefused("Only 2 left", self.basket.move_to_basket, "toy")

    def test_move_refuses_new_item_when_basket_is_full(self):
        self.save("food", 1)
        self.fill_basket()
        self.assertRefused(FULL_MESSAGE, self.basket.move_to_basket, "food")

    def test_move_to_item_already_in_full_basket_is_allowed(self):
        self.save("item0", 2)
        self.fill_basket()
        self.basket.move_to_basket("item0")
        self.assertEqual(self.basket.items["item0"], 3)
        self.assertEqual(self.basket.saved, {})


if __name__ == "__main__":
    unittest.main()
