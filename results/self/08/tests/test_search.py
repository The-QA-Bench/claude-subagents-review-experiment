import unittest

from shop.search import SearchError, search


def product(name, category="Dogs", stock=1, hidden=False):
    return {"name": name, "category": category, "stock": stock, "hidden": hidden}


def names(result):
    return [p["name"] for p in result["products"]]


class MinimumLengthTests(unittest.TestCase):
    """AC1"""

    def assert_too_short(self, text):
        with self.assertRaises(SearchError) as caught:
            search([product("Rope toy")], text)
        self.assertEqual(str(caught.exception), "Type at least 3 characters")

    def test_two_characters_are_rejected(self):
        self.assert_too_short("to")

    def test_empty_search_is_rejected(self):
        self.assert_too_short("")

    def test_spaces_at_either_end_are_not_counted(self):
        self.assert_too_short("  to  ")

    def test_three_characters_are_accepted(self):
        self.assertEqual(names(search([product("Rope toy")], "toy")), ["Rope toy"])

    def test_spaces_inside_the_search_are_counted(self):
        self.assertEqual(names(search([product("Rope toy")], "o t")), ["Rope toy"])


class MatchingTests(unittest.TestCase):
    """AC2"""

    def test_finds_product_by_name(self):
        products = [product("Rope toy"), product("Ball")]
        self.assertEqual(names(search(products, "rope")), ["Rope toy"])

    def test_finds_product_by_category(self):
        products = [product("Ball", "Dogs"), product("Feather", "Cats")]
        self.assertEqual(names(search(products, "cats")), ["Feather"])

    def test_every_word_must_be_found(self):
        self.assertEqual(names(search([product("Rope toy")], "rope bone")), [])

    def test_capitals_in_search_and_product_are_ignored(self):
        products = [product("ROPE Toy", "DoGs")]
        self.assertEqual(names(search(products, "rOpE dOgS")), ["ROPE Toy"])

    def test_words_can_be_in_any_order(self):
        self.assertEqual(names(search([product("Rope toy")], "toy rope")), ["Rope toy"])

    def test_words_can_be_split_between_name_and_category(self):
        products = [product("Rope toy", "Dogs")]
        self.assertEqual(names(search(products, "dogs rope")), ["Rope toy"])


    def test_a_word_cannot_span_name_and_category(self):
        self.assertEqual(names(search([product("Rope toy", "Dogs")], "toydog")), [])

class HiddenProductTests(unittest.TestCase):
    """AC3"""

    def test_hidden_products_are_not_found_or_counted(self):
        products = [product("Rope toy"), product("Rope bone", hidden=True)]
        result = search(products, "rope")
        self.assertEqual(names(result), ["Rope toy"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["pages"], 1)


    def test_hidden_products_take_no_place_on_a_page_or_add_a_page(self):
        visible = [product(f"Toy {n:02d}") for n in range(24)]
        hidden = product("Toy !", hidden=True)  # would sort first
        result = search([hidden] + visible, "toy")
        self.assertEqual(names(result), [p["name"] for p in visible])
        self.assertEqual((result["total"], result["pages"]), (24, 1))

class OrderingTests(unittest.TestCase):
    """AC4"""

    def test_in_stock_comes_before_out_of_stock(self):
        products = [product("Toy A", stock=0), product("Toy B", stock=5)]
        self.assertEqual(names(search(products, "toy")), ["Toy B", "Toy A"])

    def test_name_match_comes_before_category_only_match(self):
        products = [product("Ball", "Toys"), product("Toy rope", "Dogs")]
        self.assertEqual(names(search(products, "toy")), ["Toy rope", "Ball"])

    def test_same_rank_is_alphabetical_whatever_the_capitals(self):
        products = [product("toy c"), product("Toy b"), product("toy A")]
        self.assertEqual(names(search(products, "toy")), ["toy A", "Toy b", "toy c"])


    def test_stock_matters_more_than_where_the_word_was_found(self):
        products = [product("Toy rope", stock=0), product("Ball", "Toys", stock=1)]
        self.assertEqual(names(search(products, "toy")), ["Ball", "Toy rope"])

    def test_amount_of_stock_does_not_affect_the_order(self):
        products = [product("Toy B", stock=50), product("Toy A", stock=1)]
        self.assertEqual(names(search(products, "toy")), ["Toy A", "Toy B"])

    def test_one_word_in_the_name_is_enough_to_rank_as_a_name_match(self):
        products = [product("Ball", "Dogs rope"), product("Rope", "Dogs")]
        self.assertEqual(names(search(products, "rope dogs")), ["Rope", "Ball"])

class PagingTests(unittest.TestCase):
    """AC5"""

    def setUp(self):
        self.products = [product(f"Toy {n:02d}") for n in range(50)]

    def test_first_page_is_the_default_and_holds_24(self):
        result = search(self.products, "toy")
        self.assertEqual(names(result), [f"Toy {n:02d}" for n in range(24)])

    def test_second_page_continues_where_the_first_ends(self):
        result = search(self.products, "toy", page=2)
        self.assertEqual(names(result), [f"Toy {n:02d}" for n in range(24, 48)])

    def test_last_page_holds_the_remainder(self):
        self.assertEqual(names(search(self.products, "toy", page=3)), ["Toy 48", "Toy 49"])

    def test_page_past_the_end_is_empty_but_keeps_totals(self):
        result = search(self.products, "toy", page=4)
        self.assertEqual(result, {"total": 50, "pages": 3, "products": []})

    def test_total_and_page_count_cover_all_pages(self):
        result = search(self.products, "toy")
        self.assertEqual((result["total"], result["pages"]), (50, 3))

    def test_whole_result_is_ordered_before_it_is_split_into_pages(self):
        products = list(reversed(self.products))
        self.assertEqual(names(search(products, "toy"))[0], "Toy 00")
        self.assertEqual(names(search(products, "toy", page=3)), ["Toy 48", "Toy 49"])

    def test_exact_multiple_of_24_has_no_extra_page(self):
        for count, pages in ((24, 1), (48, 2)):
            with self.subTest(count=count):
                products = [product(f"Toy {n:02d}") for n in range(count)]
                self.assertEqual(search(products, "toy")["pages"], pages)

if __name__ == "__main__":
    unittest.main()
