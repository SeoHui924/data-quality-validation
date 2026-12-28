"""Evaluate configurable example thresholds and write aggregate results only."""

import json
from pathlib import Path

from quality import audit

CONFIG = Path(__file__).with_name("thresholds.json")


def evaluate(result: dict, limits: dict) -> list:
    """Mark unavailable denominators explicitly rather than counting them as a pass."""
    rates = {
        "max_failed_rate": result["failed"] / result["rows"]
        if result["rows"]
        else None,
        "min_code_rate": result["code_rate"],
        "min_event_coverage": result["event_coverage"],
    }
    if rates.keys() != limits.keys() or any(
        type(v) not in (int, float) or not 0 <= v <= 1 for v in limits.values()
    ):
        raise ValueError("Invalid thresholds")
    checks = []
    for key, value in rates.items():
        limit = limits[key]
        if value is None:
            status = "NO_DATA"
        else:
            valid = value <= limit if key.startswith("max") else value >= limit
            status = "PASS" if valid else "FAIL"
        checks.append((key, value, limit, status))
    return checks


def write(rows, mapping: dict, destination: Path, config: Path = CONFIG) -> bool:
    """Return True only if every configured rule passes."""
    data = audit(rows, mapping, max_issues=0)
    checks = evaluate(data, json.loads(config.read_text(encoding="utf-8")))
    with destination.open("x", encoding="utf-8") as f:
        print("# Data quality report\n", file=f)
        print(
            f"Rows {data['rows']} · Failed rows {data['failed']} · Violations {data['violations']}\n",
            file=f,
        )
        print("| Rule | Actual | Limit | Status |\n|---|---:|---:|---|", file=f)
        for rule, val, limit, status in checks:
            actual = "—" if val is None else f"{val:.2%}"
            print(f"| {rule} | {actual} | {limit:.2%} | {status} |", file=f)
    return all(r[-1] == "PASS" for r in checks)


if __name__ == "__main__":
    from demo import MAPPING, ROWS

    ok = write(ROWS, MAPPING, Path("quality-report.md"))
    print("PASS" if ok else "REVIEW")
