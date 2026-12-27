"""Device Treg ledger. Use USD decimal strings. Pending caps count as spent."""

import argparse, json, sqlite3
from settings import SETTINGS
from decimal import Decimal
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def money(value):
    v = Decimal(value) * 1000000
    if not v.is_finite() or v < 0 or v != v.to_integral_value():
        raise ValueError("Expected positive USD with at most six decimals")
    return int(v)


def run(db, action, key, balance, amount, month):
    db.execute("BEGIN IMMEDIATE")
    db.execute(
        "CREATE TABLE IF NOT EXISTS calls (id TEXT PRIMARY KEY, month TEXT, cap INTEGER, actual INTEGER)"
    )

    def total(where, args=()):
        return db.execute(
            "SELECT COALESCE(SUM(COALESCE(actual,cap)),0) FROM calls WHERE " + where,
            args,
        ).fetchone()[0]

    pending = total("actual IS NULL")
    available = min(2000000 - total("month=?", (month,)), balance - pending)
    if action == "reserve":
        if not key or not 0 < amount <= available:
            raise ValueError("Paid call blocked: missing ID or insufficient budget")
        db.execute("INSERT INTO calls VALUES (?,?,?,NULL)", (key, month, amount))
    if action == "settle":
        if (
            not key
            or db.execute(
                "UPDATE calls SET actual=? WHERE id=? AND actual IS NULL AND cap>=?",
                (amount, key, amount),
            ).rowcount
            != 1
        ):
            raise ValueError("Check receipt and pending reservation before continuing")
    charged = total("month=?", (month,))
    db.commit()
    return dict(
        month=month,
        used_or_reserved_usd=charged / 1e6,
        remaining_usd=(2000000 - charged) / 1e6,
        balance_usd=balance / 1e6,
        low_balance=balance < 250000,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["status", "reserve", "settle"])
    p.add_argument("balance", type=money)
    p.add_argument("key", nargs="?")
    p.add_argument("amount", nargs="?", type=money)
    args = p.parse_args()
    if args.action != "status" and not SETTINGS["paid"]:
        p.error("Metered calls disabled on this device")
    path = Path(SETTINGS["ledger"]).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        print(
            json.dumps(
                run(
                    db,
                    args.action,
                    args.key,
                    args.balance,
                    args.amount,
                    datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m"),
                )
            )
        )
