"""Tests for REQ-03: Delivery charges. Money is in pence."""
import unittest

from shop.delivery import DeliveryError, quote


def item(price, quantity=1, oversized=False, gift_card=False):
    return {"price": price, "quantity": quantity,
            "oversized": oversized, "gift_card": gift_card}


class StandardAndExpressTests(unittest.TestCase):  # AC1
    def test_standard_costs_395_below_40_pounds(self):
        self.assertEqual(quote([item(1000)])["charge"], 395)

    def test_standard_is_not_free_one_penny_below_40_pounds(self):
        self.assertEqual(quote([item(3999)])["charge"], 395)

    def test_standard_is_free_at_exactly_40_pounds(self):
        self.assertEqual(quote([item(4000)])["charge"], 0)

    def test_standard_is_free_above_40_pounds(self):
        self.assertEqual(quote([item(5000)])["charge"], 0)

    def test_quantity_counts_towards_free_delivery(self):
        self.assertEqual(quote([item(2000, quantity=2)])["charge"], 0)

    def test_discount_taking_basket_below_40_pounds_means_standard_is_charged(self):
        self.assertEqual(quote([item(4500)], discount=501)["charge"], 395)

    def test_standard_is_free_when_basket_is_exactly_40_pounds_after_discount(self):
        self.assertEqual(quote([item(4500)], discount=500)["charge"], 0)

    def test_express_costs_695(self):
        self.assertEqual(quote([item(1000)], express=True)["charge"], 695)

    def test_express_is_never_free(self):
        self.assertEqual(quote([item(10000)], express=True)["charge"], 695)


class RemoteAreaTests(unittest.TestCase):  # AC2
    def test_remote_adds_400_to_standard(self):
        self.assertEqual(quote([item(1000)], remote=True)["charge"], 795)

    def test_remote_adds_400_even_when_standard_is_free(self):
        self.assertEqual(quote([item(4000)], remote=True)["charge"], 400)

    def test_express_to_remote_area_is_refused_with_message(self):
        with self.assertRaises(DeliveryError) as caught:
            quote([item(1000)], express=True, remote=True)
        self.assertEqual(str(caught.exception),
                         "Express isn't available in your area")


class OversizedTests(unittest.TestCase):  # AC3
    def test_oversized_item_adds_500(self):
        self.assertEqual(quote([item(1000, oversized=True)])["charge"], 895)

    def test_oversized_surcharge_is_added_once_for_several_items_and_quantities(self):
        items = [item(500, quantity=3, oversized=True),
                 item(500, oversized=True)]
        self.assertEqual(quote(items)["charge"], 895)

    def test_oversized_surcharge_applies_when_standard_is_free(self):
        self.assertEqual(quote([item(4000, oversized=True)])["charge"], 500)

    def test_oversized_surcharge_applies_to_express(self):
        result = quote([item(1000, oversized=True)], express=True)
        self.assertEqual(result["charge"], 1195)


class MemberTests(unittest.TestCase):  # AC4
    def test_member_pays_half_of_standard_rounded_down(self):
        self.assertEqual(quote([item(1000)], member=True)["charge"], 197)

    def test_member_pays_half_of_express_rounded_down(self):
        result = quote([item(1000)], express=True, member=True)
        self.assertEqual(result["charge"], 347)

    def test_member_discount_includes_remote_and_oversized_extras(self):
        result = quote([item(1000, oversized=True)], remote=True, member=True)
        self.assertEqual(result["charge"], 647)  # (395 + 400 + 500) // 2

    def test_member_with_free_delivery_pays_nothing(self):
        self.assertEqual(quote([item(4000)], member=True)["charge"], 0)


class MessageTests(unittest.TestCase):  # AC5
    def test_message_says_how_much_more_to_spend(self):
        self.assertEqual(quote([item(2750)])["message"],
                         "Spend £12.50 more for free delivery")

    def test_message_when_one_penny_short(self):
        self.assertEqual(quote([item(3999)])["message"],
                         "Spend £0.01 more for free delivery")

    def test_message_amount_is_based_on_basket_after_discount(self):
        self.assertEqual(quote([item(4500)], discount=750)["message"],
                         "Spend £2.50 more for free delivery")

    def test_no_message_at_exactly_40_pounds(self):
        self.assertIsNone(quote([item(4000)])["message"])

    def test_no_message_for_remote_area_when_standard_is_free(self):
        self.assertIsNone(quote([item(4000)], remote=True)["message"])

    def test_message_amount_is_not_changed_by_extras_or_membership(self):
        result = quote([item(2750, oversized=True)], remote=True, member=True)
        self.assertEqual(result["message"],
                         "Spend £12.50 more for free delivery")


class GiftCardTests(unittest.TestCase):  # AC6
    NOTHING = {"charge": 0, "message": None}

    def test_gift_cards_only_has_no_charge_and_no_message(self):
        self.assertEqual(quote([item(1000, gift_card=True)]), self.NOTHING)

    def test_gift_cards_only_has_no_charge_with_express_remote_and_member(self):
        result = quote([item(1000, gift_card=True)],
                       express=True, remote=True, member=True)
        self.assertEqual(result, self.NOTHING)

    def test_gift_cards_do_not_count_towards_40_pounds(self):
        items = [item(2750), item(5000, gift_card=True)]
        self.assertEqual(quote(items), {
            "charge": 395,
            "message": "Spend £12.50 more for free delivery"})


if __name__ == "__main__":
    unittest.main()
