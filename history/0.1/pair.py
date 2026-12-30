#!/usr/bin/env python3
"""Pair 0.1, a reference reader for state reports. Requires Python 3.9+.

Run with no arguments for a demo, --test for checks or --rules for a short
model prompt. Read a UTF-8 file with 'python pair.py path' or pipe one to
'python pair.py -'. One JSON snapshot per nonempty input line.
The reader never invokes actions. Reports are claims supplied by the caller.
"""
import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys

RULES = ("Each paragraph starts with entity property then source value pairs. "
         "Keep latest per source, preserving conflicts. ? clears. "
         "Exclude goal (target) and maybe (guess) from evidence.")
DEMO = """door state camera open sensor closed goal closed
camera closed
sensor ?
camera ? maybe closed

game gpu monitor 3060 goal 5060
monitor 5060"""


@dataclass
class Frame:
    entity: str
    prop: str
    channels: dict[str, str] = field(default_factory=dict)

    def apply(self, words):
        if len(words) < 2 or len(words) % 2:
            raise ValueError("expected one or more complete source/value pairs")
        if "?" in words[::2]:
            raise ValueError("? can only appear in a value slot")
        for source, value in zip(words[::2], words[1::2]):
            if value == "?":
                self.channels.pop(source, None)
            else:
                self.channels[source] = value

    def snapshot(self):
        reports = {s: v for s, v in self.channels.items()
                   if s not in ("goal", "maybe")}
        values = set(reports.values())
        if not reports:
            status = "unknown"
        elif len(values) > 1:
            status = "conflict"
        elif len(reports) == 1:
            status = "single"
        else:
            status = "agreement"
        goal = self.channels.get("goal")
        if goal is None:
            comparison = "absent"
        elif len(values) != 1:
            comparison = "unresolved"
        elif goal in values:
            comparison = "match"
        else:
            comparison = "mismatch"
        return {"entity": self.entity, "property": self.prop, "reports": reports,
                "goal": goal, "maybe": self.channels.get("maybe"),
                "evidence": status, "goal_comparison": comparison}


def read(text):
    """Yield a new snapshot for every nonblank line, in order."""
    frame = None
    for line_number, line in enumerate(text.splitlines(), 1):
        words = line.split()
        if not words:
            frame = None
            continue
        try:
            if frame is None:
                if len(words) < 4 or "?" in words[:2]:
                    raise ValueError("expected entity property followed by a pair")
                frame = Frame(*words[:2])
                words = words[2:]
            frame.apply(words)
        except ValueError as error:
            raise ValueError(f"line {line_number}: {error}") from error
        yield frame.snapshot()


def check():
    cases = [
        ("door state goal closed", "unknown", "unresolved"),
        ("door state maybe open", "unknown", "absent"),
        ("door state camera open goal closed", "single", "mismatch"),
        ("door state camera closed maybe open goal closed", "single", "match"),
        ("door state a closed b open goal closed", "conflict", "unresolved"),
        ("door state a closed b open c open goal open", "conflict", "unresolved"),
        ("door state a closed b open\nb closed goal closed", "agreement", "match"),
        ("door state a closed b closed goal open", "agreement", "mismatch"),
        ("door state a open a closed goal closed", "single", "match"),
        ("door state a open b closed\na ?", "single", "absent"),
        ("door state a open goal open\na ? maybe open", "unknown", "unresolved"),
        ("door state a open goal closed\ngoal ?", "single", "absent"),
        ("door state a open\n\nroom state goal warm", "unknown", "unresolved"),
        ("game gpu monitor 3060 goal 5060\nmonitor 5060", "single", "match"),
    ]
    for sample, status, comparison in cases:
        result = list(read(sample))[-1]
        if (result["evidence"], result["goal_comparison"]) != (status, comparison):
            raise AssertionError((sample, result))
    bad = ["a b", "a b c", "? b c d", "a ? c d", "a b ? d", "a b c d\nx"]
    for sample in bad:
        try:
            list(read(sample))
        except ValueError:
            continue
        raise AssertionError(sample)
    snapshots = list(read(DEMO))
    if (snapshots[0]["reports"] != {"camera": "open", "sensor": "closed"}
            or snapshots[3]["maybe"] != "closed" or snapshots[4]["maybe"] is not None):
        raise AssertionError("history, hypothesis or reset failed")
    print(f"Passed {len(cases)} state cases, {len(bad)} rejected inputs and one history check.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--test", action="store_true")
    choices.add_argument("--rules", action="store_true")
    parser.add_argument("file", nargs="?", help="UTF-8 text file, or - for stdin")
    args = parser.parse_args()
    if args.test:
        check()
    elif args.rules:
        print(RULES)
    else:
        try:
            if args.file is None:
                data = DEMO
            elif args.file == "-":
                data = sys.stdin.read()
            else:
                data = Path(args.file).read_text(encoding="utf-8")
            for state in read(data):
                print(json.dumps(state, ensure_ascii=False))
        except (OSError, ValueError) as error:
            parser.error(str(error))


if __name__ == "__main__":
    main()
