#!/usr/bin/env python3
"""BTC Tomorrow: The Sharpest One-Line Call -- make.fun entry.

Writes one sentence to /output/entry.txt: an exact BTC/USD close call for
tomorrow, plus the single catalyst behind it. The call is date-adaptive:
the program works out tomorrow in UTC, looks up that date in the shipped
market snapshot (market.json), and falls back to the standing thesis for
any date outside the calendar, so a grade run on any day in the window
still produces a sharp, on-subject call.

Thesis (Dec 11, 2026): the Fed hiked 25bp on Dec 9 to 4.00-4.25% with
17 of 18 officials pencilling in two or more further hikes in 2027, and
November CPI came in sticky at 3.7% year on year on Dec 10. BTC gave back
its whole mid-week bounce above $50,000 and trades near $46,600, with
options gamma deeply negative (-$45.9M net) and put open interest
clustered at the $45,000 strike for the Dec 12-13 expiries. Dealers short
gamma hedge a falling market by selling into it, so the weekend drift is
down toward the put cluster -- not a crash, a grind. Once the cluster is
tested and holds, buyers step back in ahead of the Dec 18 Bank of Japan
decision.

Standard library only. No network, no secrets, no environment reads, no
input files beyond the shipped market.json. Deterministic: the same run
date always produces the same line.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "market.json"

# Where the grader reads the entry. In the sandbox /output exists; when
# run locally without it, fall back to a file next to the program so the
# line can still be inspected.
OUT_DIR = Path("/output") if Path("/output").is_dir() else HERE
OUT_FILE = OUT_DIR / "entry.txt"

MAX_CHARS = 160


def load_snapshot():
    with open(SNAPSHOT, "r", encoding="utf-8") as fh:
        return json.load(fh)


def build_call(tomorrow, snapshot):
    """Return the one-sentence call for `tomorrow` (a date)."""
    calls = snapshot["calls"]
    key = tomorrow.isoformat()
    if key in calls:
        entry = calls[key]
    else:
        entry = snapshot["fallback"]
    price = entry["price_usd"]
    catalyst = entry["catalyst"]
    label = tomorrow.strftime("%b %-d")
    return f"Tomorrow, {label}, BTC closes at ${price:,} as {catalyst}."


def validate(text):
    """The gate: UTF-8, 1-160 chars, not only whitespace, one sentence."""
    if not text or text != text.strip():
        raise ValueError("entry must be non-empty with no surrounding whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} cap")
    if text.count(". ") != 0 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    text.encode("utf-8")  # raises on non-UTF-8-encodable content
    return text


def main():
    snapshot = load_snapshot()
    tomorrow = date.today() + timedelta(days=1)
    line = validate(build_call(tomorrow, snapshot))
    OUT_FILE.write_text(line, encoding="utf-8")
    print(f"tomorrow: {tomorrow.isoformat()}")
    print(f"chars: {len(line)}")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
