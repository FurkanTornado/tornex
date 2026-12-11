#!/usr/bin/env python3
"""Ensure standalone profiles ship byte-identical mechanical checkers."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FILES = ("scripts/check_all.py", "scripts/test_check_all.py")
PROFILES = ("tornex-heavy", "tornex-medium", "tornex-light")


def main() -> int:
    problems = []
    for relative in FILES:
        copies = [(ROOT / profile / relative) for profile in PROFILES]
        if not all(path.is_file() and not path.is_symlink() for path in copies):
            problems.append(f"missing or symlinked shared validator file: {relative}")
        else:
            reference = copies[0].read_bytes()
            if any(path.read_bytes() != reference for path in copies[1:]):
                problems.append(f"profiles differ: {relative}")
    if problems:
        for problem in problems:
            print(f"FAIL PROFILE_SYNC {problem}")
        print(f"SUMMARY PASS=0 WARNING=0 FAIL={len(problems)}")
        return 1
    print("PASS PROFILE_SYNC Heavy, Medium, and Light validator files are byte-identical")
    print("SUMMARY PASS=1 WARNING=0 FAIL=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
