"""Report all violated rules, but count each failed row just once."""

import re
from collections import Counter
from datetime import date


def is_mapped(value: object) -> bool:
    return type(value) is int and value > 0


def audit(rows, mapping: dict, *, max_issues: int | None = None) -> dict:
    """Count all violations even when the row-level detail limit is reached."""
    if max_issues is not None and (type(max_issues) is not int or max_issues < 0):
        raise ValueError("invalid issue limit")
    failed = 0
    issues, counts = [], Counter()
    codes, events = set(), set()
    matched = total = coded = 0
    for total, (event, person, code, start, end) in enumerate(rows, 1):
        flags = []
        event = str(event).strip() if event is not None else ""
        code = str(code).strip() if code is not None else ""
        if not event:
            flags.append("missing_event")
        elif event in events:
            flags.append("duplicate_event")
        events.add(event)
        if not re.fullmatch(r"[0-9]{9}", str(person or "").strip()):
            flags.append("invalid_id")
        if not code:
            flags.append("missing_code")
        else:
            coded += 1
            codes.add(code)
            if is_mapped(mapping.get(code)):
                matched += 1
            else:
                flags.append("unmapped")
        try:
            if date.fromisoformat(end) < date.fromisoformat(start):
                flags.append("reversed_dates")
        except (TypeError, ValueError):
            flags.append("invalid_date")
        if flags:
            counts.update(flags)
            failed += 1
            if max_issues is None or len(issues) < max_issues:
                issues.append({"row": total, "rules": flags})
    return {
        "rows": total,
        "failed": failed,
        "omitted": failed - len(issues),
        "coded_rows": coded,
        "mapped_rows": matched,
        "distinct_codes": len(codes),
        "violations": sum(counts.values()),
        "rules": dict(counts),
        "issues": issues,
        "code_rate": sum(is_mapped(mapping.get(c)) for c in codes) / len(codes)
        if codes
        else None,
        "event_coverage": matched / coded if coded else None,
    }
