from datetime import timedelta


class BookingError(Exception):
    pass


class Diary:
    def __init__(self):
        self.bookings = []  # {"customer": name, "start": datetime, "large": bool}

    def book(self, customer, start, now, large=False):
        self._check(customer, start, now, large, self.bookings)
        booking = {"customer": customer, "start": start, "large": large}
        self.bookings.append(booking)
        return booking

    def move(self, booking, start, now):
        """Returns the fee in pence."""
        others = [b for b in self.bookings if b is not booking]
        self._check(booking["customer"], start, now, booking["large"], others)
        fee = self._fee(booking, now)
        booking["start"] = start
        return fee

    def cancel(self, booking, now):
        """Returns the fee in pence."""
        self.bookings = [b for b in self.bookings if b is not booking]
        return self._fee(booking, now)

    def _check(self, customer, start, now, large, others):
        if not timedelta(hours=2) <= start - now <= timedelta(days=14):
            raise BookingError("Choose a time from 2 hours to 14 days ahead")
        end = start + self._length(large)
        if any(start < b["start"] + self._length(b["large"]) and b["start"] < end for b in others):
            raise BookingError("This slot has just been taken")
        if len([b for b in others if b["customer"] == customer and b["start"] > now]) >= 3:
            raise BookingError("You already have 3 bookings")

    def _length(self, large):
        return timedelta(minutes=90 if large else 60)

    def _fee(self, booking, now):
        return 0 if booking["start"] - now >= timedelta(hours=24) else 1000
