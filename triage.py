"""Triage a failed CI build log.

A generic demo of the idea: pull the root-cause error out of a build log, then
decide whether it's a *code* failure (something a change broke) or an
*infrastructure* failure (agent, network, disk, etc.) by matching the error
against a small catalog of known infra issues.

Usage:
    python triage.py sample_logs/infra_failure.log
    python triage.py sample_logs/code_failure.log
"""

import argparse
import json
import re
import sys

# Lines that usually carry the real reason a build failed.
ERROR_HINTS = (
    "error:",
    "fatal:",
    "exception",
    "no space left",
    "connection refused",
    "connection reset",
    "could not resolve host",
    "timed out",
    "etimedout",
    "port 443",
)

# Generic summary lines that aren't the real root cause, so we skip them.
SKIP_HINTS = (
    "build failed",
    "1 error generated",
    "errors generated",
)


def candidate_errors(lines):
    """Return all log lines that look like they carry an error, newest first."""
    candidates = []
    for line in reversed(lines):
        low = line.lower()
        if any(skip in low for skip in SKIP_HINTS):
            continue
        if any(hint in low for hint in ERROR_HINTS):
            candidates.append(line.strip())
    return candidates


def triage(lines, known_issues):
    """Return (root_cause_line, verdict, detail).

    Infra wins if *any* candidate error line matches a known infra pattern,
    even when a later symptom line (e.g. "restore failed") sits on top of it.
    """
    candidates = candidate_errors(lines)

    for line in candidates:
        for issue in known_issues:
            if re.search(issue["pattern"], line, re.IGNORECASE):
                return line, "Infra", issue["cause"]

    root = candidates[0] if candidates else (lines[-1].strip() if lines else "")
    return root, "Dev", "No known infra pattern matched; likely a code/test change."


def main():
    parser = argparse.ArgumentParser(description="Triage a failed CI build log.")
    parser.add_argument("logfile")
    parser.add_argument("--known-issues", default="known_issues.json")
    args = parser.parse_args()

    with open(args.logfile, encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    with open(args.known_issues, encoding="utf-8") as f:
        known_issues = json.load(f)

    error_line, verdict, detail = triage(lines, known_issues)

    print(f"Root cause : {error_line}")
    print(f"Verdict    : {verdict}")
    print(f"Detail     : {detail}")

    # Non-zero exit for infra so a pipeline could branch on it.
    sys.exit(0 if verdict == "Dev" else 2)


if __name__ == "__main__":
    main()
