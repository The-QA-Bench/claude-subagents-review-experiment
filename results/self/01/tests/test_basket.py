"""Tests for REQ-01: Basket and saved items."""
import unittest

from shop.basket import Basket, BasketError

RANGE = "Choose a quantity from 1 to 20"
FULL = "Your basket is full"


class BasketTestCase(unittest.TestCase):
    def setUp(self):
        stock = {f"item{n}": 50 for n in range(12)}
        stock.update({"food": 50, "toy": 5, "gone": 0})
        self.basket = Basket(stock)

    def fill(self, count=10):
        for n in range(count):
            self.basket.add(f"item{n}", 1)

    def assertRefused(self, message, action, *args):
        with self.assertRaises(BasketError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)


class QuantityLimits(BasketTestCase):  # AC1
    def test_add_accepts_1_and_20(self):
        self.basket.add("food", 1)
        self.basket.add("item0", 20)
        self.assertEqual(self.basket.items, {"food": 1, "item0": 20})

    def test_add_refuses_below_1_and_above_20(self):
        for quantity in (0, -1, 21):
            with self.subTest(quantity=quantity):
                self.assertRefused(RANGE, self.basket.add, "food", quantity)
        self.assertEqual(self.basket.items, {})

    def test_update_refuses_negative_and_above_20(self):
        for quantity in (-1, 21):
            with self.subTest(quantity=quantity):
                self.assertRefused(RANGE, self.basket.update, "food", quantity)
        self.assertEqual(self.basket.items, {})

    def test_update_accepts_1_and_20(self):
        for quantity in (1, 20):
            self.basket.update("food", quantity)
            self.assertEqual(self.basket.items, {"food": quantity})

    def test_add_total_above_20_is_refused(self):
        self.basket.add("food", 15)
        self.assertRefused(RANGE, self.basket.add, "food", 6)
        self.assertEqual(self.basket.items, {"food": 15})

    def test_add_of_zero_or_less_to_item_already_held_is_refused(self):
        self.basket.add("food", 5)
        for quantity in (0, -1):
            with self.subTest(quantity=quantity):
                self.assertRefused(RANGE, self.basket.add, "food", quantity)
        self.assertEqual(self.basket.items, {"food": 5})

    def test_all_of_the_stock_can_be_held(self):
        self.basket.add("toy", 5)
        self.assertEqual(self.basket.items, {"toy": 5})

    def test_more_than_stock_is_refused_by_add_and_update(self):
        for action in (self.basket.add, self.basket.update):
            with self.subTest(action=action.__name__):
                self.assertRefused("Only 5 left", action, "toy", 6)
        self.assertEqual(self.basket.items, {})

    def test_add_total_above_stock_is_refused(self):
        self.basket.add("toy", 3)
        self.assertRefused("Only 5 left", self.basket.add, "toy", 3)
        self.assertEqual(self.basket.items, {"toy": 3})

    def test_out_of_stock_and_unknown_items_show_only_0_left(self):
        for item in ("gone", "unknown"):
            with self.subTest(item=item):
                self.assertRefused("Only 0 left", self.basket.add, item, 1)
        self.assertEqual(self.basket.items, {})


class AddAndUpdate(BasketTestCase):  # AC2
    def test_add_adds_to_what_is_there(self):
        self.basket.add("food", 2)
        self.basket.add("food", 3)
        self.assertEqual(self.basket.items, {"food": 5})

    def test_update_replaces_the_quantity(self):
        self.basket.add("food", 8)
        self.basket.update("food", 3)
        self.assertEqual(self.basket.items, {"food": 3})

    def test_update_checks_only_the_new_quantity_against_stock(self):
        self.basket.add("toy", 4)
        self.basket.update("toy", 5)
        self.assertEqual(self.basket.items, {"toy": 5})

    def test_update_to_0_leaves_the_saved_copy(self):
        self.basket.add("food", 2)
        self.basket.save_for_later("food")
        self.basket.add("food", 1)
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {})
        self.assertEqual(self.basket.saved, {"food": 2})

    def test_update_to_0_removes_only_that_item(self):
        self.basket.add("food", 2)
        self.basket.add("toy", 1)
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {"toy": 1})

    def test_update_to_0_for_item_not_in_basket_does_nothing(self):
        self.basket.add("toy", 1)
        self.basket.update("food", 0)
        self.assertEqual(self.basket.items, {"toy": 1})


class DifferentItems(BasketTestCase):  # AC3
    def test_tenth_item_is_accepted(self):
        self.fill()
        self.assertEqual(len(self.basket.items), 10)

    def test_eleventh_item_is_refused_by_add_and_update(self):
        self.fill()
        before = dict(self.basket.items)
        for action in (self.basket.add, self.basket.update):
            with self.subTest(action=action.__name__):
                self.assertRefused(FULL, action, "food", 1)
        self.assertEqual(self.basket.items, before)

    def test_full_basket_still_allows_changing_an_item_it_holds(self):
        self.fill()
        self.basket.add("item0", 2)
        self.basket.update("item1", 4)
        self.assertEqual(self.basket.items["item0"], 3)
        self.assertEqual(self.basket.items["item1"], 4)

    def test_removing_an_item_frees_a_place(self):
        self.fill()
        self.basket.update("item0", 0)
        self.basket.add("food", 1)
        self.assertIn("food", self.basket.items)


class SaveForLater(BasketTestCase):  # AC4
    def test_moves_item_and_quantity_to_saved(self):
        self.basket.add("food", 4)
        self.basket.add("toy", 1)
        self.basket.save_for_later("food")
        self.assertEqual(self.basket.items, {"toy": 1})
        self.assertEqual(self.basket.saved, {"food": 4})

    def test_quantities_of_an_already_saved_item_are_added(self):
        for quantity in (15, 12):
            self.basket.add("food", quantity)
            self.basket.save_for_later("food")
        # 27 is over the basket's 20: saved items have no such limit.
        self.assertEqual(self.basket.saved, {"food": 27})
        self.assertEqual(self.basket.items, {})

    def test_saved_list_can_hold_more_than_10_different_items(self):
        for n in range(11):
            self.basket.add(f"item{n}", 1)
            self.basket.save_for_later(f"item{n}")
        self.assertEqual(len(self.basket.saved), 11)

    def test_saved_items_do_not_count_towards_the_10_item_limit(self):
        self.basket.add("food", 1)
        self.basket.save_for_later("food")
        self.fill()
        self.assertEqual(len(self.basket.items), 10)

    def test_saved_quantity_does_not_count_towards_20_or_stock(self):
        self.basket.add("toy", 5)
        self.basket.save_for_later("toy")
        self.basket.add("toy", 5)
        self.basket.add("food", 20)
        self.basket.save_for_later("food")
        self.basket.add("food", 20)
        self.assertEqual(self.basket.items, {"toy": 5, "food": 20})

    def test_saved_total_can_exceed_stock(self):
        for _ in range(2):
            self.basket.add("toy", 4)
            self.basket.save_for_later("toy")
        self.assertEqual(self.basket.saved, {"toy": 8})


class MoveToBasket(BasketTestCase):  # AC5 and AC6
    def save(self, item, quantity):
        self.basket.add(item, quantity)
        self.basket.save_for_later(item)

    def assertMoveRefused(self, message, item):
        items, saved = dict(self.basket.items), dict(self.basket.saved)
        self.assertRefused(message, self.basket.move_to_basket, item)
        self.assertEqual(self.basket.items, items)
        self.assertEqual(self.basket.saved, saved)

    def test_moves_whole_saved_quantity_back(self):
        self.save("food", 4)
        self.save("toy", 1)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 4})
        self.assertEqual(self.basket.saved, {"toy": 1})

    def test_adds_to_quantity_already_in_basket(self):
        self.save("food", 4)
        self.basket.add("food", 3)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 7})
        self.assertEqual(self.basket.saved, {})

    def test_move_can_make_exactly_20(self):
        self.save("food", 15)
        self.basket.add("food", 5)
        self.basket.move_to_basket("food")
        self.assertEqual(self.basket.items, {"food": 20})

    def test_move_can_take_all_of_the_stock(self):
        self.save("toy", 3)
        self.basket.add("toy", 2)
        self.basket.move_to_basket("toy")
        self.assertEqual(self.basket.items, {"toy": 5})

    def test_move_can_fill_the_10th_place(self):
        self.save("food", 1)
        self.fill(9)
        self.basket.move_to_basket("food")
        self.assertEqual(len(self.basket.items), 10)

    def test_total_above_20_is_refused(self):
        self.save("food", 15)
        self.basket.add("food", 6)
        self.assertMoveRefused(RANGE, "food")

    def test_saved_quantity_above_20_is_refused(self):
        self.save("food", 15)
        self.save("food", 15)
        self.assertMoveRefused(RANGE, "food")

    def test_total_above_stock_is_refused(self):
        self.save("toy", 3)
        self.basket.add("toy", 3)
        self.assertMoveRefused("Only 5 left", "toy")

    def test_stock_that_has_dropped_since_saving_is_applied(self):
        self.save("food", 4)
        self.basket.stock["food"] = 2
        self.assertMoveRefused("Only 2 left", "food")

    def test_full_basket_refuses_a_new_item(self):
        self.save("food", 1)
        self.fill()
        self.assertMoveRefused(FULL, "food")

    def test_full_basket_accepts_an_item_it_already_holds(self):
        self.save("item0", 2)
        self.fill()
        self.basket.move_to_basket("item0")
        self.assertEqual(self.basket.items["item0"], 3)
        self.assertEqual(self.basket.saved, {})


class RefusedChangesLeaveListsAlone(BasketTestCase):  # AC6
    def test_refused_add_and_update_change_neither_list(self):
        self.basket.add("toy", 2)
        self.basket.save_for_later("toy")
        self.basket.add("toy", 3)
        cases = [
            (RANGE, self.basket.add, 0),
            (RANGE, self.basket.update, -1),
            (RANGE, self.basket.update, 21),
            ("Only 5 left", self.basket.add, 3),
            ("Only 5 left", self.basket.update, 6),
        ]
        for message, action, quantity in cases:
            with self.subTest(action=action.__name__, quantity=quantity):
                self.assertRefused(message, action, "toy", quantity)
                self.assertEqual(self.basket.items, {"toy": 3})
                self.assertEqual(self.basket.saved, {"toy": 2})

    def test_saving_or_moving_an_absent_item_changes_neither_list(self):
        self.basket.add("toy", 2)
        self.basket.save_for_later("toy")
        self.basket.add("food", 3)
        # The requirement does not say whether these raise, or with what,
        # so only the two lists are checked.
        for action, item in ((self.basket.save_for_later, "item0"),
                             (self.basket.move_to_basket, "food")):
            with self.subTest(action=action.__name__):
                try:
                    action(item)
                except Exception:
                    pass
                self.assertEqual(self.basket.items, {"food": 3})
                self.assertEqual(self.basket.saved, {"toy": 2})


if __name__ == "__main__":
    unittest.main()
