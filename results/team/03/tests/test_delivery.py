"""Tests for REQ-03: Delivery charges. Money is in pence."""
import unittest

from shop.delivery import DeliveryError, quote


def item(price, quantity=1, oversized=False, gift_card=False):
    return {"price": price, "quantity": quantity,
            "oversized": oversized, "gift_card": gift_card}


class StandardAndExpressChargeTests(unittest.TestCase):
    """AC1"""

    def test_standard_costs_395_below_40_pounds(self):
        self.assertEqual(quote([item(1000)])["charge"], 395)

    def test_standard_costs_395_one_penny_below_40_pounds(self):
        self.assertEqual(quote([item(3999)])["charge"], 395)

    def test_standard_is_free_at_exactly_40_pounds(self):
        self.assertEqual(quote([item(4000)])["charge"], 0)

    def test_standard_is_free_above_40_pounds(self):
        self.assertEqual(quote([item(4001)])["charge"], 0)

    def test_quantity_counts_towards_free_delivery(self):
        self.assertEqual(quote([item(2000, quantity=2)])["charge"], 0)

    def test_several_lines_add_up_towards_free_delivery(self):
        self.assertEqual(quote([item(2500), item(1500)])["charge"], 0)

    def test_standard_is_free_when_exactly_40_pounds_after_discount(self):
        self.assertEqual(quote([item(4500)], discount=500)["charge"], 0)

    def test_standard_is_charged_when_discount_takes_basket_below_40_pounds(self):
        self.assertEqual(quote([item(4499)], discount=500)["charge"], 395)

    def test_express_costs_695_below_40_pounds(self):
        self.assertEqual(quote([item(1000)], express=True)["charge"], 695)

    def test_express_is_not_free_at_or_above_40_pounds(self):
        for price in (4000, 10000):
            with self.subTest(price=price):
                self.assertEqual(quote([item(price)], express=True)["charge"], 695)

    def test_discounted_basket_of_several_lines_reaching_40_pounds_is_free(self):
        self.assertEqual(quote([item(2500), item(2000)], discount=500),
                         {"charge": 0, "message": None})

    def test_discounted_basket_of_quantity_two_reaching_40_pounds_is_free(self):
        self.assertEqual(quote([item(2250, quantity=2)], discount=500),
                         {"charge": 0, "message": None})


class RemoteAreaTests(unittest.TestCase):
    """AC2"""

    def test_remote_adds_400_to_standard(self):
        self.assertEqual(quote([item(1000)], remote=True)["charge"], 795)

    def test_remote_adds_400_when_standard_is_free(self):
        self.assertEqual(quote([item(4000)], remote=True)["charge"], 400)

    def test_express_to_remote_area_is_refused_with_message(self):
        for price in (1000, 5000):
            with self.subTest(price=price):
                with self.assertRaises(DeliveryError) as caught:
                    quote([item(price)], express=True, remote=True)
                self.assertEqual(str(caught.exception),
                                 "Express isn't available in your area")

    def test_member_is_also_refused_express_to_remote_area(self):
        with self.assertRaises(DeliveryError) as caught:
            quote([item(1000)], express=True, remote=True, member=True)
        self.assertEqual(str(caught.exception),
                         "Express isn't available in your area")


class OversizedItemTests(unittest.TestCase):
    """AC3"""

    def test_oversized_item_adds_500(self):
        self.assertEqual(quote([item(1000, oversized=True)])["charge"], 895)

    def test_oversized_quantity_is_charged_once(self):
        items = [item(500, quantity=3, oversized=True)]
        self.assertEqual(quote(items)["charge"], 895)

    def test_several_oversized_lines_are_charged_once(self):
        items = [item(500, oversized=True), item(600, oversized=True)]
        self.assertEqual(quote(items)["charge"], 895)

    def test_one_oversized_item_in_mixed_basket_adds_500(self):
        items = [item(500), item(600, oversized=True)]
        self.assertEqual(quote(items)["charge"], 895)

    def test_oversized_adds_500_when_standard_is_free(self):
        self.assertEqual(quote([item(4000, oversized=True)])["charge"], 500)

    def test_oversized_adds_500_to_express(self):
        items = [item(1000, oversized=True)]
        self.assertEqual(quote(items, express=True)["charge"], 1195)

    def test_oversized_line_listed_first_adds_500(self):
        items = [item(600, oversized=True), item(500)]
        self.assertEqual(quote(items)["charge"], 895)

    def test_oversized_gift_card_adds_nothing(self):
        # Assumes a gift card can be flagged oversized. AC6 says a basket of
        # only gift cards has no charge, so the card is taken not to add one.
        items = [item(1000), item(500, oversized=True, gift_card=True)]
        self.assertEqual(quote(items)["charge"], 395)


class MemberTests(unittest.TestCase):
    """AC4"""

    def test_member_pays_half_of_standard_rounded_down(self):
        self.assertEqual(quote([item(1000)], member=True)["charge"], 197)

    def test_member_pays_half_of_express_rounded_down(self):
        self.assertEqual(
            quote([item(1000)], express=True, member=True)["charge"], 347)

    def test_member_pays_half_of_total_including_extras(self):
        items = [item(1000, oversized=True)]
        # (395 + 400 + 500) / 2 = 647.5
        self.assertEqual(quote(items, remote=True, member=True)["charge"], 647)

    def test_member_pays_half_of_extras_when_standard_is_free(self):
        items = [item(4000, oversized=True)]
        self.assertEqual(quote(items, remote=True, member=True)["charge"], 450)

    def test_member_pays_nothing_when_delivery_is_free(self):
        self.assertEqual(quote([item(4000)], member=True)["charge"], 0)


class MessageTests(unittest.TestCase):
    """AC5"""

    def test_message_states_amount_still_needed(self):
        self.assertEqual(quote([item(2750)])["message"],
                         "Spend £12.50 more for free delivery")

    def test_message_when_one_penny_short(self):
        self.assertEqual(quote([item(3999)])["message"],
                         "Spend £0.01 more for free delivery")

    def test_amount_needed_is_worked_out_after_discount(self):
        self.assertEqual(quote([item(4200)], discount=500)["message"],
                         "Spend £3.00 more for free delivery")

    def test_message_shown_for_remote_standard_below_40_pounds(self):
        self.assertEqual(quote([item(3000)], remote=True)["message"],
                         "Spend £10.00 more for free delivery")

    def test_message_shown_to_members_below_40_pounds(self):
        self.assertEqual(quote([item(3000)], member=True)["message"],
                         "Spend £10.00 more for free delivery")

    def test_no_message_when_standard_is_free(self):
        self.assertIsNone(quote([item(4000)])["message"])

    def test_no_message_when_standard_is_free_but_extras_are_charged(self):
        items = [item(4000, oversized=True)]
        self.assertIsNone(quote(items, remote=True)["message"])

    def test_no_message_for_express_at_or_above_40_pounds(self):
        self.assertEqual(quote([item(5000)], express=True),
                         {"charge": 695, "message": None})

    @unittest.skip("Open question on AC5: should express below 40 pounds show "
                   "the 'Spend ... more' message? The code returns no message.")
    def test_message_for_express_below_40_pounds(self):
        # Literal reading of AC5: standard delivery is not free for this basket.
        self.assertEqual(quote([item(1000)], express=True)["message"],
                         "Spend £30.00 more for free delivery")

    def test_discount_of_whole_basket_leaves_40_pounds_still_needed(self):
        self.assertEqual(quote([item(1000)], discount=1000),
                         {"charge": 395,
                          "message": "Spend £40.00 more for free delivery"})


class GiftCardTests(unittest.TestCase):
    """AC6"""

    def test_gift_cards_only_has_no_charge_and_no_message(self):
        cards = [item(1000, quantity=2, gift_card=True)]
        for options in ({}, {"express": True}, {"remote": True},
                        {"member": True}):
            with self.subTest(**options):
                self.assertEqual(quote(cards, **options),
                                 {"charge": 0, "message": None})

    def test_gift_cards_only_to_remote_area_by_express_is_not_refused(self):
        # Assumes AC6 (no charge) beats AC2 (express refused in remote areas).
        self.assertEqual(
            quote([item(1000, gift_card=True)], express=True, remote=True),
            {"charge": 0, "message": None})

    def test_gift_cards_do_not_count_towards_40_pounds(self):
        items = [item(3000), item(2000, gift_card=True)]
        self.assertEqual(quote(items),
                         {"charge": 395,
                          "message": "Spend £10.00 more for free delivery"})

    def test_free_delivery_when_other_items_reach_40_pounds(self):
        items = [item(4000), item(1000, gift_card=True)]
        self.assertEqual(quote(items), {"charge": 0, "message": None})


if __name__ == "__main__":
    unittest.main()
