class ReturnError(Exception):
    pass


class OrderLine:
    def __init__(self, paid, quantity, delivered, sale=False, food=False):
        self.paid = paid            # pence for the whole line, after any discount
        self.quantity = quantity
        self.delivered = delivered  # date
        self.sale = sale
        self.food = food
        self.returned = 0
        self.refunded = 0           # pence

    def return_items(self, quantity, today, opened=False, member=False):
        """Returns {"refund": pence, "to": "card" or "store credit"}."""
        days = (today - self.delivered).days
        if days > (60 if member else 30):
            raise ReturnError("The return window has closed")
        if opened and self.food:
            raise ReturnError("Opened food can't be returned")
        left = self.quantity - self.returned
        if quantity > left:
            raise ReturnError(f"You can return up to {left}")
        if quantity == left:
            refund = self.paid - self.refunded
        else:
            refund = self.paid * quantity // self.quantity
        self.returned += quantity
        self.refunded += refund
        return {"refund": refund, "to": "store credit" if self.sale or days > 30 else "card"}
