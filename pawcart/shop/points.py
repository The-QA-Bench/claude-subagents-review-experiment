from datetime import timedelta


class PointsError(Exception):
    pass


class Points:
    def __init__(self):
        self.orders = {}  # order id -> {"total", "date", "left", "refunded"}, oldest first

    def balance(self, today):
        return sum(o["left"] for o in self._usable(today))

    def spent(self):
        return sum(o["total"] for o in self.orders.values() if not o["refunded"])

    def delivered(self, order_id, total, today):
        """total is in pence."""
        if order_id in self.orders:
            return
        points = total // 100
        if self.spent() >= 50000:
            points *= 2
        self.orders[order_id] = {"total": total, "date": today, "left": points, "refunded": False}

    def refunded(self, order_id):
        order = self.orders[order_id]
        order["left"] = 0
        order["refunded"] = True

    def swap(self, today):
        """Returns the voucher value in pence."""
        vouchers = self.balance(today) // 100
        if vouchers == 0:
            raise PointsError("You need 100 points")
        to_use = vouchers * 100
        for order in self._usable(today):
            used = min(order["left"], to_use)
            order["left"] -= used
            to_use -= used
        return vouchers * 500

    def _usable(self, today):
        return [o for o in self.orders.values() if today - o["date"] <= timedelta(days=365)]
