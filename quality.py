"""Report all violated rules, but count each failed row just once."""
from collections import Counter
from datetime import date
import re


def audit(rows, mapping):
    issues, counts = [], Counter()
    codes, events = set(), set()
    matched = total = coded = 0
    for total, (event, person, code, start, end) in enumerate(rows, 1):
        flags = []
        if not event:
            flags.append("missing_event")
        elif event in events:
            flags.append("duplicate_event")
        events.add(event)
        if not re.fullmatch(r"[0-9]{9}", person or ""):
            flags.append("invalid_id")
        if not code:
            flags.append("missing_code")
        else:
            coded += 1
            codes.add(code)
            if mapping.get(code):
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
            issues.append({"row": total, "rules": flags})
    return dict(rows=total, failed=len(issues), violations=sum(counts.values()),
                rules=dict(counts), issues=issues,
                code_rate=sum(bool(mapping.get(c)) for c in codes)/len(codes) if codes else None,
                event_coverage=matched/coded if coded else None)
