"""B. Accumulate all three metrics during one pass through each batch."""
import sys
from telemetry import emit, events, settings


def summarize(rows):
    errors = slow = latency_sum = 0
    for latency, error in events(rows):
        if error:
            errors += 1
        if latency >= 150:
            slow += 1
        latency_sum += latency
    return errors, slow, latency_sum


if __name__ == "__main__":
    rows, passes = settings(sys.argv[1])
    totals = [0, 0, 0]
    for _ in range(passes):
        for i, value in enumerate(summarize(rows)):
            totals[i] += value
    emit(rows, passes, totals)
