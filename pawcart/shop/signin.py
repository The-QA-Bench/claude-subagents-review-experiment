from datetime import timedelta


class Account:
    def __init__(self, password):
        self.reset_password(password)

    def reset_password(self, password):
        self.password = password
        self.wrong = []        # times of recent wrong passwords
        self.locked_until = None
        self.next_lock = timedelta(minutes=15)

    def sign_in(self, password, now):
        if self.locked_until and now < self.locked_until:
            return "locked"
        if password == self.password:
            self.wrong = []
            self.next_lock = timedelta(minutes=15)
            return "ok"
        self.wrong = [t for t in self.wrong if now - t <= timedelta(minutes=30)]
        self.wrong.append(now)
        if len(self.wrong) < 5:
            return "wrong password"
        self.wrong = []
        self.locked_until = now + self.next_lock
        self.next_lock = min(self.next_lock * 2, timedelta(hours=4))
        return "locked"
