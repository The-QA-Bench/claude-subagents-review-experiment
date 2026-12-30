"""Tests for REQ-08: Product search."""

import unittest

from shop.search import SearchError, search


def product(name, category="Dogs", stock=4, hidden=False):
    return {"name": name, "category": category, "stock": stock, "hidden": hidden}


def names(result):
    return [p["name"] for p in result["products"]]


class MinimumLengthTests(unittest.TestCase):
    """AC1"""

    def setUp(self):
        self.products = [product("Rope toy")]

    def assert_too_short(self, text):
        with self.assertRaises(SearchError) as caught:
            search(self.products, text)
        self.assertEqual(str(caught.exception), "Type at least 3 characters")

    def test_two_characters_are_rejected(self):
        self.assert_too_short("ro")

    def test_empty_search_is_rejected(self):
        self.assert_too_short("")

    def test_only_spaces_are_rejected(self):
        self.assert_too_short("     ")

    def test_spaces_at_either_end_are_not_counted(self):
        self.assert_too_short("  ro  ")

    def test_three_characters_are_accepted(self):
        self.assertEqual(names(search(self.products, "rop")), ["Rope toy"])

    def test_three_characters_with_outer_spaces_are_accepted(self):
        self.assertEqual(names(search(self.products, "  rop  ")), ["Rope toy"])

    def test_spaces_between_words_are_counted(self):
        self.assertEqual(names(search(self.products, "r t")), ["Rope toy"])


class MatchingTests(unittest.TestCase):
    """AC2"""

    def setUp(self):
        self.products = [product("Rope toy", "Dogs")]

    def assert_found(self, text):
        self.assertEqual(names(search(self.products, text)), ["Rope toy"])

    def assert_not_found(self, text):
        self.assertEqual(names(search(self.products, text)), [])

    def test_word_in_name_is_found(self):
        self.assert_found("rope")

    def test_word_in_category_is_found(self):
        self.assert_found("dogs")

    def test_capital_letters_in_search_are_ignored(self):
        self.assert_found("ROPE DoGs")

    def test_capital_letters_in_product_are_ignored(self):
        self.products = [product("ROPE TOY", "DOGS")]
        self.assertEqual(names(search(self.products, "rope dogs")), ["ROPE TOY"])

    def test_words_can_be_in_any_order(self):
        self.assert_found("toy rope")

    def test_words_can_be_split_between_name_and_category(self):
        self.assert_found("dogs rope")

    def test_every_word_must_be_present(self):
        self.assert_not_found("rope cats")


class HiddenProductTests(unittest.TestCase):
    """AC3"""

    def test_hidden_product_is_not_found_or_counted(self):
        result = search([product("Rope toy", hidden=True)], "rope")
        self.assertEqual(result, {"total": 0, "pages": 0, "products": []})

    def test_hidden_products_do_not_add_to_total_or_pages(self):
        visible = [product(f"Toy {i:02}") for i in range(24)]
        hidden = [product("Toy hidden", hidden=True)]
        result = search(visible + hidden, "toy")
        self.assertEqual((result["total"], result["pages"]), (24, 1))
        self.assertNotIn("Toy hidden", names(result))


class OrderingTests(unittest.TestCase):
    """AC4"""

    def test_in_stock_comes_before_out_of_stock(self):
        products = [product("Ball A", stock=0), product("Ball B", stock=1)]
        self.assertEqual(names(search(products, "ball")), ["Ball B", "Ball A"])

    def test_stock_matters_more_than_name_match(self):
        products = [
            product("Ball", "Toys", stock=0),
            product("Rope", "Ball games", stock=1),
        ]
        self.assertEqual(names(search(products, "ball")), ["Rope", "Ball"])

    def test_name_match_comes_before_category_only_match(self):
        products = [product("Anchor", "Ball games"), product("Zed ball", "Toys")]
        self.assertEqual(names(search(products, "ball")), ["Zed ball", "Anchor"])

    def test_one_word_of_the_search_in_name_counts_as_name_match(self):
        products = [
            product("Anchor", "Rope toys"),
            product("Zed rope", "Toys"),
        ]
        self.assertEqual(names(search(products, "rope toys")), ["Zed rope", "Anchor"])

    def test_equal_rank_is_alphabetical_ignoring_capitals(self):
        products = [product("ball C"), product("Ball b"), product("ball A")]
        self.assertEqual(
            names(search(products, "ball")), ["ball A", "Ball b", "ball C"]
        )

    def test_out_of_stock_products_follow_the_same_ordering(self):
        products = [
            product("Anchor", "Ball games", stock=0),
            product("zed ball", stock=0),
            product("Big ball", stock=0),
        ]
        self.assertEqual(
            names(search(products, "ball")), ["Big ball", "zed ball", "Anchor"]
        )


class PagingTests(unittest.TestCase):
    """AC5"""

    def setUp(self):
        # Reversed, so that paging before sorting would give the wrong pages.
        self.products = [product(f"Toy {i:02}") for i in reversed(range(50))]
        self.expected = [f"Toy {i:02}" for i in range(50)]

    def test_default_page_is_page_one_with_24_products(self):
        result = search(self.products, "toy")
        self.assertEqual(names(result), self.expected[:24])
        self.assertEqual(result, search(self.products, "toy", page=1))

    def test_second_page_holds_the_next_24(self):
        result = search(self.products, "toy", page=2)
        self.assertEqual(names(result), self.expected[24:48])

    def test_last_page_holds_the_remainder(self):
        result = search(self.products, "toy", page=3)
        self.assertEqual(names(result), self.expected[48:])

    def test_page_past_the_end_is_empty_but_keeps_totals(self):
        result = search(self.products, "toy", page=4)
        self.assertEqual(result, {"total": 50, "pages": 3, "products": []})

    def test_every_page_gives_total_and_number_of_pages(self):
        for page in (1, 2, 3):
            with self.subTest(page=page):
                result = search(self.products, "toy", page=page)
                self.assertEqual((result["total"], result["pages"]), (50, 3))

    def test_number_of_pages_at_page_boundaries(self):
        for count, pages in ((1, 1), (24, 1), (25, 2), (48, 2), (49, 3)):
            with self.subTest(count=count):
                result = search(self.products[:count], "toy")
                self.assertEqual((result["total"], result["pages"]), (count, pages))

    def test_no_results_gives_zero_total_and_pages(self):
        result = search(self.products, "fish")
        self.assertEqual(result, {"total": 0, "pages": 0, "products": []})


if __name__ == "__main__":
    unittest.main()
