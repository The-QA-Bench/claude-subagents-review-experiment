class CodeError(Exception):
    pass


def discount(code, items, today, codes, orders_before=0):
    """items: [{"price": 1250, "quantity": 2, "sale": False}]. Money is in pence.

    codes: {"PAWS10": {"percent": 10, "ends": date, "minimum": 2500, "cap": 1000}}
    A code has "percent" or "amount". "minimum", "cap" and "first_order" are optional.
    """
    rule = codes.get(code)
    if rule is None:
        raise CodeError("This code isn't valid")
    if today > rule["ends"]:
        raise CodeError("This code has expired")
    if rule.get("first_order") and orders_before > 0:
        raise CodeError("This code is for first orders")
    everything = sum(i["price"] * i["quantity"] for i in items)
    if everything < rule.get("minimum", 0):
        raise CodeError(f"Spend £{rule['minimum'] / 100:.2f} or more to use this code")
    full_price = sum(i["price"] * i["quantity"] for i in items if not i["sale"])
    if "amount" in rule:
        return min(rule["amount"], full_price)
    off = full_price * rule["percent"] // 100
    return min(off, rule.get("cap", off))
