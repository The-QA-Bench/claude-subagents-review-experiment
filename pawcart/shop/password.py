from datetime import timedelta


class Login:
    def __init__(self, email, password):
        self.email = email
        self.passwords = [password]  # newest last
        self.changed_at = None

    def change(self, new, now):
        if self.changed_at and now - self.changed_at < timedelta(hours=24):
            return ["You changed your password recently"]
        problems = []
        if not 12 <= len(new) <= 64:
            problems.append("Use 12 to 64 characters")
        if not (any(c.isalpha() for c in new) and any(c.isdigit() for c in new)):
            problems.append("Use a letter and a digit")
        name = self.email.split("@")[0].lower()
        if len(name) >= 3 and name in new.lower():
            problems.append("Don't use your email name")
        if new in self.passwords[-3:]:
            problems.append("Don't reuse a recent password")
        if not problems:
            self.passwords.append(new)
            self.changed_at = now
        return problems
