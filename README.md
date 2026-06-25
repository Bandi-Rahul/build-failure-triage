# Build Failure Triage

[![CI](https://github.com/Bandi-Rahul/build-failure-triage/actions/workflows/ci.yml/badge.svg)](https://github.com/Bandi-Rahul/build-failure-triage/actions/workflows/ci.yml)

A small tool that triages a failed CI build log: it pulls out the likely
**root-cause error**, then decides whether the failure is a **code** problem
(a change broke something) or an **infrastructure** problem (agent, network,
disk, DNS, timeouts) by matching against a catalog of known infra patterns.

> This is a generic, self-contained demo of an internal triage tool I worked on.
> The real version pulled logs from the CI system and filed bugs automatically;
> this one runs on sample logs with no private data.

## What it does

1. Reads a build log and finds the most likely root-cause line
2. Matches it against `known_issues.json` (regex patterns for infra failures)
3. Prints a verdict — `Infra` (with the known cause) or `Dev` — and exits
   non-zero on infra so a pipeline can branch on the result

## Run it

```bash
python triage.py sample_logs/infra_failure.log   # -> Infra (DNS)
python triage.py sample_logs/code_failure.log    # -> Dev
```

Add your own patterns to `known_issues.json` to catch more infra cases.

## Stack

Python (standard library only)
