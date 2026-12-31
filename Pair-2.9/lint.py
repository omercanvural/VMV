"""Optional preflight. Only the teacher's public examples and candidate lines are needed.

No rule inference, label lookup, or replacement generation. This was NOT in the model loop.
"""
import argparse
from pathlib import Path
import re

from family import FORMATS, decide
from study import parse


def conflicts(fmt, examples, candidates):
    """Return line numbers with their first counterexample. Reject bad-sized batches."""
    if len(examples) != len(candidates) or not examples:
        raise ValueError('Give one rule for each nonempty example row')
    flags = {}
    for i, (row, line) in enumerate(zip(examples, candidates), 1):
        items = row.split()
        if not items or any(not re.fullmatch('[0-3]{4}', x) for x in items):
            raise ValueError(f'Invalid examples on line {i}')
        try:
            rule = parse(fmt, line)
        except (TypeError, ValueError):
            flags[i] = 'invalid'
            continue
        for x in items:
            if decide(rule, x[:3]) != x[-1]:
                flags[i] = x
                break
    return flags


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('format', choices=FORMATS)
    p.add_argument('examples', type=Path, help='One line of XYZr groups per rule')
    p.add_argument('rules', type=Path, help='One candidate per line')
    args = p.parse_args()
    errors = conflicts(args.format, args.examples.read_text().splitlines(), args.rules.read_text().splitlines())
    print(' '.join(f'{i}={value}' for i,value in errors.items()) or 'OK')
    raise SystemExit(1 if errors else 0)
