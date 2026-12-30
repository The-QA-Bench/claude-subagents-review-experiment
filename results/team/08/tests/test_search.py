import unittest

from shop.search import SearchError, search

TOO_SHORT = "Type at least 3 characters"


def product(name, category="Dogs", stock=4, hidden=False):
    return {"name": name, "category": category, "stock": stock, "hidden": hidden}


def names(result):
    return [p["name"] for p in result["products"]]


class MinimumLengthTests(unittest.TestCase):
    """AC1"""

    def assert_too_short(self, text):
        with self.assertRaises(SearchError) as caught:
            search([product("Rope toy")], text)
        self.assertEqual(str(caught.exception), TOO_SHORT)

    def test_empty_search_is_refused(self):
        self.assert_too_short("")

    def test_two_characters_are_refused(self):
        self.assert_too_short("ro")

    def test_spaces_only_are_refused(self):
        self.assert_too_short("     ")

    def test_spaces_at_either_end_are_not_counted(self):
        self.assert_too_short("  ro  ")

    def test_three_characters_are_accepted(self):
        self.assertEqual(names(search([product("Rope toy")], "rop")), ["Rope toy"])

    def test_three_characters_with_spaces_at_either_end_are_accepted(self):
        self.assertEqual(names(search([product("Rope toy")], "  rop  ")), ["Rope toy"])

    def test_space_inside_the_search_is_counted(self):
        self.assertEqual(names(search([product("Rope toy")], "o t")), ["Rope toy"])


class MatchingTests(unittest.TestCase):
    """AC2"""

    def test_word_in_name_is_found(self):
        self.assertEqual(names(search([product("Rope toy")], "rope")), ["Rope toy"])

    def test_word_in_category_is_found(self):
        self.assertEqual(names(search([product("Rope toy")], "dogs")), ["Rope toy"])

    def test_capitals_in_the_search_are_ignored(self):
        self.assertEqual(names(search([product("rope toy")], "ROPE")), ["rope toy"])

    def test_capitals_in_the_name_are_ignored(self):
        self.assertEqual(names(search([product("ROPE TOY")], "rope")), ["ROPE TOY"])

    def test_capitals_in_the_category_are_ignored(self):
        products = [product("Rope toy", category="DOGS")]
        self.assertEqual(names(search(products, "dogs")), ["Rope toy"])

    def test_words_can_be_in_any_order(self):
        self.assertEqual(names(search([product("Rope toy")], "toy rope")), ["Rope toy"])

    def test_words_can_be_split_between_name_and_category(self):
        self.assertEqual(names(search([product("Rope toy")], "dogs rope")), ["Rope toy"])

    def test_product_missing_one_of_the_words_is_not_found(self):
        result = search([product("Rope toy")], "rope cats")
        self.assertEqual(result["total"], 0)
        self.assertEqual(names(result), [])

    def test_word_spanning_name_and_category_is_not_found(self):
        result = search([product("Rope toy", category="Dogs")], "toydogs")
        self.assertEqual(result["total"], 0)

    def test_only_matching_products_are_returned(self):
        products = [product("Rope toy"), product("Squeaky ball")]
        self.assertEqual(names(search(products, "rope")), ["Rope toy"])


class HiddenProductTests(unittest.TestCase):
    """AC3"""

    def test_hidden_product_is_not_found_or_counted(self):
        result = search([product("Rope toy", hidden=True)], "rope")
        self.assertEqual(result, {"total": 0, "pages": 0, "products": []})

    def test_hidden_products_do_not_add_to_total_or_pages(self):
        products = [product(f"Toy {i:02}") for i in range(24)]
        products.append(product("Toy hidden", hidden=True))
        result = search(products, "toy")
        self.assertEqual(result["total"], 24)
        self.assertEqual(result["pages"], 1)
        self.assertNotIn("Toy hidden", names(result))


    def test_hidden_products_do_not_take_places_on_a_page(self):
        products = [product("Aaa toy", hidden=True)]
        products += [product(f"Toy {i:02}") for i in range(25)]
        first = search(products, "toy")
        second = search(products, "toy", page=2)
        self.assertEqual(names(first), [f"Toy {i:02}" for i in range(24)])
        self.assertEqual(names(second), ["Toy 24"])
        self.assertEqual(first["total"], 25)


class OrderingTests(unittest.TestCase):
    """AC4"""

    def test_in_stock_comes_before_out_of_stock(self):
        products = [product("Ant toy", stock=0), product("Bee toy", stock=1)]
        self.assertEqual(names(search(products, "toy")), ["Bee toy", "Ant toy"])

    def test_stock_outranks_name_match(self):
        products = [
            product("Toy bone", category="Dogs", stock=0),
            product("Rope", category="Toys", stock=2),
        ]
        self.assertEqual(names(search(products, "toy")), ["Rope", "Toy bone"])

    def test_name_match_comes_before_category_only_match(self):
        products = [
            product("Ball", category="Toys"),
            product("Toy mouse", category="Cats"),
        ]
        self.assertEqual(names(search(products, "toy")), ["Toy mouse", "Ball"])

    def test_extra_spaces_do_not_count_as_a_name_match(self):
        products = [
            product("Ball", category="Toys"),
            product("Toy mouse", category="Cats"),
        ]
        self.assertEqual(names(search(products, "  toy  ")), ["Toy mouse", "Ball"])

    def test_category_only_matches_are_alphabetical(self):
        for stock in (4, 0):
            with self.subTest(stock=stock):
                products = [
                    product("rope", category="Toys", stock=stock),
                    product("Ball", category="Toys", stock=stock),
                ]
                self.assertEqual(names(search(products, "toy")), ["Ball", "rope"])

    def test_a_word_other_than_the_last_in_the_name_ranks_first(self):
        products = [
            product("Ball", category="Cats toys"),
            product("Toy mouse", category="Cats"),
        ]
        self.assertEqual(names(search(products, "toy cats")), ["Toy mouse", "Ball"])

    def test_one_word_of_the_search_in_the_name_is_enough_to_rank_first(self):
        products = [
            product("Ball", category="Dog toys"),
            product("Rope", category="Dog toys"),
        ]
        self.assertEqual(names(search(products, "dog rope")), ["Rope"])
        self.assertEqual(names(search(products, "dog toys")), ["Ball", "Rope"])
        products.append(product("Zebra toys", category="Dog things"))
        self.assertEqual(
            names(search(products, "dog toys")), ["Zebra toys", "Ball", "Rope"]
        )

    def test_more_words_in_the_name_does_not_rank_higher(self):
        products = [
            product("Zebra dog toy", category="Pets"),
            product("Apple toy", category="Dogs"),
        ]
        self.assertEqual(
            names(search(products, "dog toy")), ["Apple toy", "Zebra dog toy"]
        )

    def test_same_group_is_alphabetical_whatever_the_capitals(self):
        products = [product("cherry toy"), product("Banana toy"), product("apple toy")]
        self.assertEqual(
            names(search(products, "toy")), ["apple toy", "Banana toy", "cherry toy"]
        )

    def test_out_of_stock_products_are_ordered_by_name_match_then_name(self):
        products = [
            product("Ball", category="Toys", stock=0),
            product("zed toy", category="Cats", stock=0),
            product("Old toy", category="Cats", stock=0),
        ]
        self.assertEqual(names(search(products, "toy")), ["Old toy", "zed toy", "Ball"])

    def test_amount_of_stock_does_not_affect_order(self):
        products = [product("Bee toy", stock=50), product("Ant toy", stock=1)]
        self.assertEqual(names(search(products, "toy")), ["Ant toy", "Bee toy"])


class PagingTests(unittest.TestCase):
    """AC5"""

    @staticmethod
    def toys(count):
        # Supplied in reverse, so that paging must happen after sorting.
        return [product(f"Toy {i:02}") for i in reversed(range(count))]

    @staticmethod
    def toy_names(start, stop):
        return [f"Toy {i:02}" for i in range(start, stop)]

    def test_first_page_is_the_default_and_holds_24(self):
        result = search(self.toys(50), "toy")
        self.assertEqual(names(result), self.toy_names(0, 24))
        self.assertEqual(result, search(self.toys(50), "toy", page=1))

    def test_second_page_holds_the_next_24(self):
        result = search(self.toys(50), "toy", page=2)
        self.assertEqual(names(result), self.toy_names(24, 48))

    def test_last_page_holds_the_remainder(self):
        result = search(self.toys(50), "toy", page=3)
        self.assertEqual(names(result), self.toy_names(48, 50))

    def test_page_past_the_end_is_empty_but_keeps_the_counts(self):
        result = search(self.toys(50), "toy", page=4)
        self.assertEqual(result, {"total": 50, "pages": 3, "products": []})

    def test_total_and_number_of_pages_cover_all_pages(self):
        for count, pages in [(0, 0), (1, 1), (23, 1), (24, 1), (25, 2), (48, 2), (49, 3)]:
            for page in (1, 2):
                with self.subTest(count=count, page=page):
                    result = search(self.toys(count), "toy", page=page)
                    self.assertEqual(result["total"], count)
                    self.assertEqual(result["pages"], pages)


if __name__ == "__main__":
    unittest.main()
