# CSPA feasibility demo

These scripts are a test workload and a command-line pilot for the proposed desktop application. They use synthetic records only. Nothing is downloaded by the scripts. Run them on a local machine in an extracted folder. Use a Python installation you trust and follow your workplace rules for software installation.

## First check, no packages required

Open a terminal in this folder. Use the active Python command for your system. On Windows this is often `py`, and on macOS it is often `python3`.

    python check.py

Expected output

    PASS smoke.json {"errors":10,"events":200,"latency_sum_ms":19900,"slow":50}

Run `python check.py --full` to check both the small and full inputs, or run individual versions with `python baseline.py smoke.json` and `python candidate.py smoke.json`. The scripts should print identical lines. Output comparison tests equivalence on this fixture only.

## Reproduce the measurement

Use CPython 3.12 with psutil 7.2.2 to match the pilot. Only pilot.py requires psutil. The checks take place on a single computer. Keep the power setting stable, avoid heavy background work and keep the machine awake. The workload may keep a logical CPU busy for several minutes. To stop from a terminal, press Ctrl+C.

Windows PowerShell

    py -3.12 -m venv .venv
    .\\.venv\\Scripts\\python.exe -m pip install psutil==7.2.2
    .\\.venv\\Scripts\\python.exe pilot.py

macOS Terminal

    python3.12 -m venv .venv
    .venv/bin/python -m pip install psutil==7.2.2
    .venv/bin/python pilot.py

The pilot runs only the two supplied scripts, with a 300-second timeout per run. It writes a time-stamped folder next to itself. Pair 0 warms up the machine. Pairs 1 through 4 are measured in AB, BA, AB, BA order. The console reports the median elapsed time of each version and the percentage change from A to B. A negative value means B took less time. The pilot omits the GUI, HTML report and automatic decision rules planned for the final tool.

## Inputs and independent checks

A builds a list per batch and scans it three times. B counts in one pass without retaining a list. For record i, latency is (37 × i + 11) modulo 200 milliseconds. Every twentieth record, starting at zero, is an error. Because 37 and 200 are coprime, every block of 200 visits each latency from 0 through 199 once. Each block has 10 errors, 50 latencies of at least 150 ms and a latency total of 19,900 ms. The checks derive expected totals directly from those properties.

benchmark.json specifies 200,000 rows and 200 passes. If either script finishes in under six seconds, increase passes for both scripts and repeat the full session. Keep rows a multiple of 200. Do not compare different settings. Use smoke.json for correctness only.

## Reading the evidence

The supplied reference folder contains one Linux pilot. It is not a Windows or macOS qualification test. Each machine will give different results.

- environment.json lists versions, settings and expected output.
- runs.csv includes pair, version, elapsed seconds, count of samples, interval-weighted process CPU percent, maximum sampled RSS in MiB, longest interval and output match.
- samples.csv includes the actual interval, process CPU, host CPU and resident memory for each reading. Host CPU is context only. Process CPU of 100% is roughly one fully used logical CPU. A run with fewer than ten readings or a gap over one second has blank resource summaries.

To check the report, exclude pair 0, split the remaining rows by version and take the median of each column separately. Compute time change as 100 × (B − A) / A using unrounded medians. Do not compare raw memory values between operating systems. The highest sampled RSS can miss brief peaks.
