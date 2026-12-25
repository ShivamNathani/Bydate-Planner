"""Compare the Python projections with the browser calculations."""

import json
import subprocess
from pathlib import Path

from engine import Plan, events, plan, results


# The browser uses short keys for each point on the chart.
FIELDS = {
    "cash": "a",
    "debt": "b",
    "payment": "c",
    "balance": "v",
    "before": "before",
    "next_debt": "w",
}


def browser_results():
    script = """
        const { result, events, base } = require('./engine.js');
        const cases = {};
        for (const event of Object.keys(events)) {
            cases[event] = {
                approved: result(base, event),
                declined: result(base, event, true)
            };
        }
        console.log(JSON.stringify(cases));
    """
    project_dir = Path(__file__).resolve().parents[1]
    output = subprocess.check_output(["node", "-e", script], cwd=project_dir)
    return json.loads(output)


def check_months(event, decision, expected):
    rows = plan(event=event, decline=decision == "declined")
    comparisons = 0
    for row, browser_row in zip(rows, expected, strict=True):
        for field, key in FIELDS.items():
            difference = abs(row[field] - browser_row[key])
            assert difference < 1e-6, (event, decision, row["month"], field)
            comparisons += 1
    return comparisons


def check_payment(event, browser):
    outcome = results(event=event)
    needed = outcome["need"]
    assert needed == browser["need"], event
    assert abs(outcome["gap"] - browser["gap"]) < 1e-5, event
    delay = outcome["delay"]
    first_month = None if delay is None else Plan().n + delay
    assert first_month == browser["alt"], event

    # The quoted deposit should cover the target. One rupee less should miss it.
    if needed is not None:
        balance = plan(event=event, override=needed)[-1]["balance"]
        assert balance >= outcome["target"] - 1e-6, event
        if needed > 0:
            lower_balance = plan(event=event, override=needed - 1)[-1]["balance"]
            assert lower_balance < outcome["target"], event


def phase(balance, payment, months, debt_share):
    """Check a period with a fixed split using the annuity formula."""
    def amount(rate):
        growth = (1 + rate) ** (1 / 12)
        opening = balance * (1 + rate) ** (months / 12)
        deposits = payment * (growth ** months - 1) / (growth - 1)
        return opening + deposits

    return debt_share * amount(0.07) + (1 - debt_share) * amount(0.03)


def mature(payment):
    first_year = phase(40_000, payment, 12, 0.8)
    month_18 = phase(first_year, payment, 6, 0.5)
    return phase(month_18, payment, 6, 0)


def check_examples():
    assert abs(mature(3000) - results()["final"]) < 1e-6
    assert results(Plan(n=6))["next_debt"] == 0
    assert results(Plan(reserve=False))["next_debt"] == 0
    assert results(Plan(stable=False))["next_debt"] == 0
    assert results(Plan(tolerant=False))["next_debt"] == 0
    assert results(Plan(n=36, flexible=True))["next_debt"] == 0.9

    assert results(Plan(saved=200_000))["need"] == 0
    assert results(Plan(cash=0, debt=0))["final"] == 112_000
    assert results(Plan(pay=0))["delay"] is None
    assert results(Plan(n=14), event="pause")["need"] is None


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so that Python checks the assertions.")

    cases = browser_results()
    comparisons = 0
    for event in events:
        for decision in ("approved", "declined"):
            comparisons += check_months(event, decision, cases[event][decision]["rows"])
        check_payment(event, cases[event]["approved"])

    check_examples()
    print(f"PASS {comparisons} comparisons across {len(events)} scenarios.")
    print("Projected balance at month 24", round(mature(3000), 2))
    print("Minimum monthly deposit", results()["need"])
    with_raise = plan(event="raise", override=3600)
    print("Balance after a raise and deposits of 3600", round(with_raise[-1]["balance"], 2))
    print("Month 18 balance", round(plan()[18]["balance"], 2))
    top_up = (132_300 - mature(3000)) / (mature(0) / 40_000)
    print("Extra amount needed upfront", round(top_up, 2))


if __name__ == "__main__":
    main()
