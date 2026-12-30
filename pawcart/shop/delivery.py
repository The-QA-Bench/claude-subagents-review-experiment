class DeliveryError(Exception):
    pass


def quote(items, discount=0, express=False, remote=False, member=False):
    """items: [{"price": 1250, "quantity": 2, "oversized": False, "gift_card": False}]

    Money is in pence. Returns {"charge": pence, "message": text or None}.
    """
    parcels = [i for i in items if not i["gift_card"]]
    if not parcels:
        return {"charge": 0, "message": None}
    if express and remote:
        raise DeliveryError("Express isn't available in your area")
    to_pay = sum(i["price"] * i["quantity"] for i in parcels) - discount
    message = None
    if express:
        charge = 695
    elif to_pay >= 4000:
        charge = 0
    else:
        charge = 395
        message = f"Spend £{(4000 - to_pay) / 100:.2f} more for free delivery"
    if remote:
        charge += 400
    if any(i["oversized"] for i in parcels):
        charge += 500
    if member:
        charge = charge // 2
    return {"charge": charge, "message": message}
