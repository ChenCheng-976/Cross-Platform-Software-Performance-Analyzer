"""A. Materialize each batch and scan it separately for three metrics."""
import sys
from telemetry import emit, events, settings


def summarize(rows):
    batch = list(events(rows))
    errors = sum(1 for _, error in batch if error)
    slow = sum(1 for latency, _ in batch if latency >= 150)
    latency_sum = sum(latency for latency, _ in batch)
    return errors, slow, latency_sum


if __name__ == "__main__":
    rows, passes = settings(sys.argv[1])
    totals = [0, 0, 0]
    for _ in range(passes):
        for i, value in enumerate(summarize(rows)):
            totals[i] += value
    emit(rows, passes, totals)
