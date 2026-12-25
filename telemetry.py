"""Deterministic synthetic telemetry shared by both demonstration scripts."""
import json
from pathlib import Path


def settings(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows, passes = data["rows"], data["passes"]
    if type(rows) is not int or type(passes) is not int:
        raise ValueError("rows and passes must be integers")
    if not (1 <= rows <= 250_000 and 1 <= passes <= 2000):
        raise ValueError("rows must be 1..250000, passes must be 1..2000")
    return rows, passes


def events(rows):
    """Generate (latency in milliseconds, error) without touching real logs."""
    for i in range(rows):
        yield ((37 * i + 11) % 200, i % 20 == 0)


def emit(rows, passes, totals):
    print(json.dumps(dict(events=rows * passes, errors=totals[0],
                          slow=totals[1], latency_sum_ms=totals[2]),
                     sort_keys=True, separators=(",", ":")))
