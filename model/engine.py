"""Estimate when a purchase is affordable. All amounts are in rupees."""

import csv
import math
import pathlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    """Defaults come from Aarav's example. Annual rates are fractions."""

    price: float = 120_000
    saved: float = 40_000
    pay: float = 3_000  # Monthly contribution
    n: int = 24  # Months until the purchase
    inflation: float = 0.05
    cash: float = 0.03
    debt: float = 0.07
    salary: float = 35_000
    reserve: bool = True
    stable: bool = True
    tolerant: bool = True
    flexible: bool = False

    def __post_init__(self):
        if not (self.price > 0 and self.saved >= 0):
            raise ValueError("Enter a positive price and non-negative savings.")
        if not (self.salary > 0 and 0 <= self.pay <= self.salary):
            raise ValueError("The monthly contribution must fit within the salary.")
        if not isinstance(self.n, int) or not 6 <= self.n <= 36:
            raise ValueError("Choose a whole number of months from 6 to 36.")
        if not all(-1 < rate < 1 for rate in (self.inflation, self.cash, self.debt)):
            raise ValueError("Enter annual rates as fractions between -1 and 1.")


# Month 0 is the opening balance. Each scenario starts from the same plan.
events = {
    "base": 0,
    "dip": 18,
    "rally": 12,
    "price": 12,
    "rate": 6,
    "raise": 12,
    "pause": 12,
    "credit": 9,
    "miss": 12,
    "early": 12,
}


def cap(p, left):
    """Return the target share in debt funds for the months left."""
    if not (p.reserve and p.stable and p.tolerant) or left <= 6:
        return 0
    if left <= 12:
        return 0.5
    if p.flexible and left > 24:
        return 0.9
    return 0.8


def monthly_payment(p, event, month, override, decline):
    if month == 0:
        return 0

    elapsed = month - events[event]
    if elapsed <= 0:
        return p.pay

    if event == "pause" and elapsed <= 2:
        return 0
    if event == "miss" and elapsed == 1:
        return 0
    if event == "early" and not decline:
        return 0

    return p.pay if override is None else override


def plan(p=Plan(), event="base", override=None, mode="policy", decline=False):
    """Project one row per month. Declining skips only the current review."""
    event_month = events[event]
    if event_month >= p.n:
        raise ValueError("The event must happen before the purchase date.")

    original_target = p.price * (1 + p.inflation) ** (p.n / 12)
    target = original_target
    if event == "price":
        # The 10% increase replaces the first year of normal inflation.
        years_left = (p.n - 12) / 12
        target = p.price * 1.10 * (1 + p.inflation) ** years_left

    def debt_share(month):
        if mode == "cash":
            return 0
        if mode == "debt":
            return 1
        if event in ("pause", "early") and month >= event_month and not decline:
            return 0
        return cap(p, p.n - month)

    share = debt_share(0)
    savings = p.saved * (1 - share)
    debt = p.saved * share
    rows = []

    for month in range(p.n + 1):
        payment = monthly_payment(p, event, month, override, decline)
        if month > 0:
            debt_rate = p.debt
            if event == "rate" and month > event_month:
                debt_rate -= 0.0025

            # The deposit arrives at month end, so it starts earning next month.
            savings = savings * (1 + p.cash) ** (1 / 12) + payment * (1 - share)
            debt = debt * (1 + debt_rate) ** (1 / 12) + payment * share

        before = savings + debt
        previous_share = share
        is_event = month == event_month

        # Stock market moves have no direct effect because this plan holds no shares.
        if is_event and event == "credit":
            debt *= 0.98
        if is_event and event == "early":
            savings += max(0, target - savings - debt)

        scheduled_review = p.n - month in (24, 12, 6)
        extra_review = is_event and event in ("pause", "early")
        if (scheduled_review or extra_review) and not (decline and is_event):
            share = debt_share(month)
            if share != previous_share or (is_event and event == "early"):
                balance = savings + debt
                savings = balance * (1 - share)
                debt = balance * share

        rows.append({
            "month": month,
            "payment": payment,
            "before": before,
            "cash": savings,
            "debt": debt,
            "balance": savings + debt,
            "prior_debt": previous_share,
            "next_debt": share,
            "target": target if month >= event_month else original_target,
        })

    return rows


def months_to_wait(p, balance, target):
    """After the deadline, keep saving in cash and update the price each month."""
    max_delay = 36 - p.n
    for extra_months in range(max_delay + 1):
        price = target * (1 + p.inflation) ** (extra_months / 12)
        if balance + 1e-7 >= price:
            return extra_months
        balance = balance * (1 + p.cash) ** (1 / 12) + p.pay
    return None  # Still short at month 36


def results(p=Plan(), event="base", mode="policy"):
    rows = plan(p, event, mode=mode)
    review = rows[events[event]]
    target = review["target"]
    final = rows[-1]["balance"]

    def final_balance(payment):
        projection = plan(p, event, override=payment, mode=mode)
        return projection[-1]["balance"]

    # Compare depositing zero with depositing one rupee each remaining payday.
    # The difference tells us what each extra rupee per month is worth at the end.
    without_deposits = final_balance(0)
    value_per_rupee = final_balance(1) - without_deposits
    if without_deposits >= target - 1e-7:
        needed = 0
    elif value_per_rupee > 1e-7:
        needed = math.ceil((target - without_deposits) / value_per_rupee - 1e-7)
    else:
        needed = None  # No paydays left before the deadline

    declined = plan(p, event, mode=mode, decline=True)
    return {
        "event": event,
        **review,
        "final": final,
        "gap": target - final,
        "need": needed,
        "extra": None if needed is None else max(0, needed - p.pay),
        "delay": months_to_wait(p, final, target),
        "declined_FV": declined[-1]["balance"],
    }


def write_csv(filename, rows):
    path = pathlib.Path(__file__).with_name(filename)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    monthly = []
    scenarios = []
    for name in events:
        for row in plan(event=name):
            monthly.append({"event": name, **row})
        scenarios.append(results(event=name))

    write_csv("monthly.csv", monthly)
    write_csv("scenarios.csv", scenarios)

    for row in scenarios:
        gap = round(row["gap"], 2)
        print(row["event"], "monthly amount needed", row["need"], "gap", gap)

    for mode in ("debt", "cash"):
        print(mode, results(mode=mode))

    examples = [Plan(inflation=0.03), Plan(inflation=0.08), Plan(debt=0.04), Plan(pay=3500)]
    for case in examples:
        outcome = results(case)
        print(round(outcome["gap"]), outcome["need"])
