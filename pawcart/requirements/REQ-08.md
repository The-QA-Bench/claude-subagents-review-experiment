# REQ-08: Product search

As a shopper, I want to search the shop, so that I find things quickly.

Code: `shop/search.py`

## Acceptance criteria

- **AC1.** A search needs at least 3 characters, not counting spaces at either end. Otherwise: "Type at least 3 characters".
- **AC2.** A product is found when every word of the search is in its name or its category, whatever the capital letters. The words can be in any order, and some can be in the name and others in the category.
- **AC3.** Hidden products are never found or counted.
- **AC4.** Products in stock come first. Within that, products with a word of the search in their name come before those found only by category. Within that, alphabetical by name, whatever the capital letters.
- **AC5.** Results come in pages of 24, starting at page 1. A page past the end is empty. The result also gives the total found across all pages, and the number of pages.
