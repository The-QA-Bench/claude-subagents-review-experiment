"""Tests for REQ-03: Delivery charges."""

import unittest

from shop.delivery import DeliveryError, quote


def item(price, quantity=1, oversized=False, gift_card=False):
    return {
        "price": price,
        "quantity": quantity,
        "oversized": oversized,
        "gift_card": gift_card,
    }


class StandardAndExpressTests(unittest.TestCase):
    """AC1."""

    def test_standard_costs_395_below_threshold(self):
        self.assertEqual(quote([item(1000)])["charge"], 395)

    def test_standard_costs_395_one_penny_below_threshold(self):
        self.assertEqual(quote([item(3999)])["charge"], 395)

    def test_standard_is_free_at_exactly_40_pounds(self):
        self.assertEqual(quote([item(4000)])["charge"], 0)

    def test_quantity_counts_towards_free_delivery(self):
        self.assertEqual(quote([item(2000, quantity=2)])["charge"], 0)

    def test_discount_taking_basket_below_threshold_means_charge(self):
        self.assertEqual(quote([item(4500)], discount=501)["charge"], 395)

    def test_express_costs_695(self):
        self.assertEqual(quote([item(1000)], express=True)["charge"], 695)

    def test_express_is_never_free(self):
        self.assertEqual(quote([item(10000)], express=True)["charge"], 695)

    def test_discount_leaving_exactly_40_pounds_is_free(self):
        self.assertEqual(quote([item(4500)], discount=500)["charge"], 0)

    def test_discount_is_taken_off_once_for_the_whole_basket(self):
        items = [item(2500), item(2000)]
        self.assertEqual(quote(items, discount=500)["charge"], 0)


class RemoteAreaTests(unittest.TestCase):
    """AC2."""

    def test_remote_adds_400(self):
        self.assertEqual(quote([item(1000)], remote=True)["charge"], 795)

    def test_remote_adds_400_when_standard_is_free(self):
        self.assertEqual(quote([item(5000)], remote=True)["charge"], 400)

    def test_express_to_remote_area_is_refused_with_message(self):
        with self.assertRaises(DeliveryError) as caught:
            quote([item(1000)], express=True, remote=True)
        self.assertEqual(
            str(caught.exception), "Express isn't available in your area"
        )

    def test_express_to_remote_area_is_refused_for_large_member_basket(self):
        with self.assertRaises(DeliveryError) as caught:
            quote([item(10000)], express=True, remote=True, member=True)
        self.assertEqual(
            str(caught.exception), "Express isn't available in your area"
        )


class OversizedTests(unittest.TestCase):
    """AC3."""

    def test_oversized_item_adds_500(self):
        self.assertEqual(quote([item(1000, oversized=True)])["charge"], 895)

    def test_oversized_surcharge_applies_once_for_many_items(self):
        items = [
            item(500, quantity=3, oversized=True),
            item(500, oversized=True),
        ]
        self.assertEqual(quote(items)["charge"], 895)

    def test_oversized_adds_500_when_standard_is_free(self):
        self.assertEqual(quote([item(5000, oversized=True)])["charge"], 500)

    def test_oversized_adds_500_to_express(self):
        result = quote([item(1000, oversized=True)], express=True)
        self.assertEqual(result["charge"], 1195)

    def test_oversized_item_is_found_when_not_listed_first(self):
        items = [item(500), item(500, oversized=True)]
        self.assertEqual(quote(items)["charge"], 895)


class MemberTests(unittest.TestCase):
    """AC4."""

    def test_member_pays_half_rounded_down(self):
        self.assertEqual(quote([item(1000)], member=True)["charge"], 197)

    def test_member_halves_total_including_extras(self):
        result = quote(
            [item(1000, oversized=True)], remote=True, member=True
        )
        self.assertEqual(result["charge"], 647)

    def test_member_pays_half_of_express_rounded_down(self):
        result = quote([item(1000)], express=True, member=True)
        self.assertEqual(result["charge"], 347)

    def test_member_pays_half_of_extras_when_standard_is_free(self):
        result = quote(
            [item(5000, oversized=True)], remote=True, member=True
        )
        self.assertEqual(result, {"charge": 450, "message": None})


class MessageTests(unittest.TestCase):
    """AC5."""

    def test_message_shows_amount_still_needed(self):
        self.assertEqual(
            quote([item(2750)])["message"],
            "Spend £12.50 more for free delivery",
        )

    def test_no_message_when_standard_is_free(self):
        self.assertIsNone(quote([item(4000)])["message"])

    def test_message_amount_is_worked_out_after_discount(self):
        self.assertEqual(
            quote([item(4500)], discount=1000)["message"],
            "Spend £5.00 more for free delivery",
        )

    def test_message_shows_a_single_penny_still_needed(self):
        self.assertEqual(
            quote([item(3999)])["message"],
            "Spend £0.01 more for free delivery",
        )

    def test_remote_and_member_orders_keep_the_message(self):
        for options in ({"remote": True}, {"member": True}):
            with self.subTest(options):
                self.assertEqual(
                    quote([item(2750)], **options)["message"],
                    "Spend £12.50 more for free delivery",
                )

    def test_no_message_when_standard_is_free_to_remote_area(self):
        self.assertIsNone(quote([item(4000)], remote=True)["message"])

    def test_no_message_for_express_when_basket_qualifies_for_free(self):
        self.assertIsNone(quote([item(4000)], express=True)["message"])


class GiftCardTests(unittest.TestCase):
    """AC6."""

    def test_gift_cards_only_has_no_charge_and_no_message(self):
        self.assertEqual(
            quote([item(2000, gift_card=True)]),
            {"charge": 0, "message": None},
        )

    def test_gift_cards_do_not_count_towards_threshold(self):
        result = quote([item(1000), item(5000, gift_card=True)])
        self.assertEqual(
            result,
            {"charge": 395, "message": "Spend £30.00 more for free delivery"},
        )

    def test_gift_cards_only_is_free_whatever_the_delivery_options(self):
        items = [item(2000, gift_card=True), item(5000, gift_card=True)]
        for express in (False, True):
            for remote in (False, True):
                for member in (False, True):
                    options = dict(
                        express=express, remote=remote, member=member
                    )
                    with self.subTest(**options):
                        self.assertEqual(
                            quote(items, **options),
                            {"charge": 0, "message": None},
                        )


if __name__ == "__main__":
    unittest.main()
