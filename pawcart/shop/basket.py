class BasketError(Exception):
    pass


class Basket:
    def __init__(self, stock):
        self.stock = stock  # item -> number in stock
        self.items = {}     # item -> quantity
        self.saved = {}     # item -> quantity

    def add(self, item, quantity):
        if quantity < 1:
            raise BasketError("Choose a quantity from 1 to 20")
        self._set(item, self.items.get(item, 0) + quantity)

    def update(self, item, quantity):
        if quantity == 0:
            self.items.pop(item, None)
            return
        self._set(item, quantity)

    def save_for_later(self, item):
        quantity = self.items.pop(item)
        self.saved[item] = self.saved.get(item, 0) + quantity

    def move_to_basket(self, item):
        self._set(item, self.items.get(item, 0) + self.saved[item])
        del self.saved[item]

    def _set(self, item, quantity):
        if not 1 <= quantity <= 20:
            raise BasketError("Choose a quantity from 1 to 20")
        if quantity > self.stock.get(item, 0):
            raise BasketError(f"Only {self.stock.get(item, 0)} left")
        if item not in self.items and len(self.items) >= 10:
            raise BasketError("Your basket is full")
        self.items[item] = quantity
