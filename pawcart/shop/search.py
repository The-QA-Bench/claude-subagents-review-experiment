class SearchError(Exception):
    pass


def search(products, text, page=1):
    """products: [{"name": "Rope toy", "category": "Dogs", "stock": 4, "hidden": False}]

    Returns {"total": number found, "pages": number of pages, "products": this page}.
    """
    if len(text.strip()) < 3:
        raise SearchError("Type at least 3 characters")
    words = text.lower().split()

    def matches(p):
        name, category = p["name"].lower(), p["category"].lower()
        return all(w in name or w in category for w in words)

    def order(p):
        name = p["name"].lower()
        return (p["stock"] == 0, not any(w in name for w in words), name)

    found = sorted((p for p in products if not p["hidden"] and matches(p)), key=order)
    start = (page - 1) * 24
    return {"total": len(found), "pages": -(-len(found) // 24), "products": found[start:start + 24]}
