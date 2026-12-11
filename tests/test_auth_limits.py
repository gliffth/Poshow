import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import accounts
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
def err(fn):
    try: fn(); return None
    except accounts.AccountError as e: return e.status
svc = accounts.AccountService()

ok(accounts.MIN_PASSWORD == 8, "the minimum password length is eight")
ok(err(lambda: svc.create_account("Short_Pw", "1234567")) == 400, "seven characters is refused")
ok(err(lambda: svc.create_account("Short_Pw", "x" * 129)) == 400, "a 129-character password is refused (it would only make hashing expensive)")
ok(svc.create_account("Long_Pw", "x" * 128)["username"] == "Long_Pw", "128 characters is fine")
ok(err(lambda: svc.authenticate("Long_Pw", "y" * 5000)) == 401, "an oversized login password is refused without being hashed")

# registrations per address
for i in range(accounts.REGISTER_PER_IP):
    svc.create_account(f"Spam_{i}", "password123", ip="9.9.9.9")
ok(err(lambda: svc.create_account("Spam_x", "password123", ip="9.9.9.9")) == 429, "the eleventh account from one address in an hour is refused")
ok(svc.create_account("Other_Ip", "password123", ip="8.8.8.8")["username"] == "Other_Ip", "another address is unaffected")
ok(svc.create_account("No_Ip", "password123")["username"] == "No_Ip", "no address (the bot, tests) is not limited")

# failed logins across usernames from one address
svc.create_account("Victim_A", "password123")
for i in range(accounts.LOGIN_FAILS_PER_IP):
    err(lambda: svc.authenticate(f"nobody_{i}", "wrongpass1", ip="7.7.7.7"))
ok(err(lambda: svc.authenticate("Victim_A", "password123", ip="7.7.7.7")) == 429, "one address guessing many usernames is stopped, even with a right password")
ok(svc.authenticate("Victim_A", "password123", ip="6.6.6.6")["username"] == "Victim_A", "the real owner from another address can still log in")
for i in range(8): err(lambda: svc.authenticate("Victim_A", "badpass123", ip="5.5.5.5"))
ok(err(lambda: svc.authenticate("Victim_A", "password123", ip="4.4.4.4")) == 429, "the per-username limit still applies")
print("ALL AUTH LIMIT TESTS PASSED")
