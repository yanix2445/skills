from budget import run, sqlite3, money

db = sqlite3.connect(":memory:")


def test(action, amount, balance="3", key="a", month="2026-12"):
    return run(db, action, key, money(balance), money(amount), month)


assert test("status", "0", "0.249")["low_balance"]
assert not test("status", "0", "0.25")["low_balance"]
assert test("reserve", "2")["remaining_usd"] == 0
for balance, amount in [("3", "0.001"), ("0.001", "1")]:
    try:
        test("reserve", amount, balance, "b")
    except ValueError:
        db.rollback()
    else:
        raise AssertionError()
assert test("settle", "0.00165")["remaining_usd"] == 1.99835
assert test("status", "0", month="2027-01")["remaining_usd"] == 2
print("Budget checks passed")
