import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

MERCHANTS = [
    ("BigBasket", 400, 2500), ("DMart", 300, 3000), ("Swiggy", 150, 700),
    ("Zomato", 150, 800), ("Uber", 80, 600), ("Ola", 80, 500),
    ("Amazon", 300, 4000), ("Flipkart", 300, 4000), ("Airtel", 299, 999),
]
SUBSCRIPTIONS = [("Netflix", 649), ("Spotify", 119)]
NEW_MERCHANTS = ["Zenith Electronics", "Lux Gadgets", "QuickGold Traders"]
BANKS = ["okhdfcbank", "oksbi", "ybl", "paytm"]


def txn(day, narration, debit, credit, rng, merchant="", label=""):
    return {"date": day, "narration": narration, "ref": str(rng.randrange(10**11, 10**12)),
            "debit": debit, "credit": credit, "merchant": merchant, "label": label}


def upi(day, merchant, amount, rng, label=""):
    t = txn(day, "", amount, 0, rng, merchant, label)
    t["narration"] = f"UPI/{t['ref']}/{merchant}@{rng.choice(BANKS)}/Payment"
    return t


def generate(seed, months):
    rng = random.Random(seed)
    txns, spends = [], []
    for offset in range(months * 30):
        day = date(2026, 1, 1) + timedelta(days=offset)
        if day.day == 1:
            txns.append(txn(day, "NEFT-ACME TECH PVT LTD-SALARY", 0, 65000, rng))
        if day.day == 5:
            txns.append(txn(day, "NEFT-RENT-LANDLORD", 18000, 0, rng))
        if day.day == 10:
            txns += [upi(day, name, amount, rng) for name, amount in SUBSCRIPTIONS]
        for _ in range(rng.choice([0, 1, 1, 2])):
            name, low, high = rng.choice(MERCHANTS)
            spends.append(upi(day, name, rng.randrange(low, high), rng))
    txns += spends

    picked = rng.sample(spends, 5)
    for t in picked[:3]:
        t["debit"] *= rng.randrange(6, 11)
        t["label"] = "spike"
    for t in picked[3:]:
        day = t["date"] + timedelta(days=rng.choice([0, 1]))
        txns.append(upi(day, t["merchant"], t["debit"], rng, "duplicate"))
    for _ in range(2):
        day = rng.choice(spends)["date"]
        txns.append(upi(day, rng.choice(NEW_MERCHANTS), rng.randrange(15000, 40000), rng,
                        "new_large_merchant"))

    txns.sort(key=lambda t: t["date"])
    balance = 100000
    for t in txns:
        balance += t["credit"] - t["debit"]
        t["balance"] = balance
    return txns


def write(txns, seed, out):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"statement_{seed}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Date", "Narration", "Ref No", "Debit", "Credit", "Balance"])
        for t in txns:
            w.writerow([t["date"].strftime("%d/%m/%Y"), t["narration"], t["ref"],
                        t["debit"] or "", t["credit"] or "", t["balance"]])
    with open(out / f"labels_{seed}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ref No", "Anomaly"])
        w.writerows((t["ref"], t["label"]) for t in txns if t["label"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--months", type=int, default=3)
    parser.add_argument("--out", type=Path, default=Path("ml/data"))
    args = parser.parse_args()
    result = generate(args.seed, args.months)
    write(result, args.seed, args.out)
    print(f"Wrote {len(result)} transactions, {sum(bool(t['label']) for t in result)} labeled")