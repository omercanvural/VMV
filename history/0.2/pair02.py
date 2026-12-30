#!/usr/bin/env python3
"""Pair 0.2 | An experiment in postfix notation for model messages.

Python 3.9+, no dependencies. Try these commands.
  python pair02.py
  python pair02.py encode door open closed closed
  python pair02.py encode lamp dim '?' bright
  python pair02.py decode wild will
  python pair02.py sentence "The crowd went wild."
  python pair02.py test
  python pair02.py table

The three slots are camera report, sensor report and goal. '?' means no
current report or no goal. Each word is a complete snapshot. Expanding a
stream prints separate Pair 0.1 paragraphs. No commands are executed.
"""
import argparse
from dataclasses import dataclass
from itertools import product
import json
import re

# Codes in increasing numerical order within each suffix. The first slot is
# most significant. These are output spellings, not a dictionary the reader
# needs. The same word works alone and following one ASCII space.
DOOR = """
    shield sand yard     dead seed award       sound mind gold
    printed hand hard    head need held        blind wind wild
    friend land card     read feed owned       road cloud cold
""".split()
LAMP = """
    mail manual mysql metal         animal annual angel until
    usual arrival individual model  ideal clinical excel marshal
    real final visual ball          approval overall Brasil natural
    foil normal horizontal roll     football journal physical protocol
    camel school kernel will        oval general crawl scroll
    coal symbol cool skill          wheel official special shell
    tail label legal hill           trail travel original literal
    portal postal tool hotel        principal thermal digital traditional
""".split()
# entity, Pair property, ordered values, native number offset, spellings
TABLE = {
    "d": ("door", "state", ("?", "open", "closed"), 0, DOOR),
    "l": ("lamp", "level", ("?", "off", "dim", "bright"), 27, LAMP),
}


@dataclass(frozen=True)
class Snapshot:
    suffix: str
    digits: tuple[int, int, int]

    def __post_init__(self):
        if self.suffix not in TABLE:
            raise ValueError("expected suffix d or l")
        base = len(TABLE[self.suffix][2])
        if len(self.digits) != 3 or any(type(x) is not int or not 0 <= x < base
                                        for x in self.digits):
            raise ValueError(f"expected three base-{base} digits")

    @property
    def rank(self):
        base = len(TABLE[self.suffix][2])
        x, y, z = self.digits
        return (x * base + y) * base + z

    @property
    def number(self):
        return TABLE[self.suffix][3] + self.rank

    @property
    def word(self):
        return TABLE[self.suffix][4][self.rank]

    def expand(self):
        entity, prop, values, _, _ = TABLE[self.suffix]
        camera, sensor, goal = (values[x] for x in self.digits)
        return f"{entity} {prop} camera {camera} sensor {sensor} goal {goal}"

    def as_dict(self):
        return dict(word=self.word, number=self.number, suffix=self.suffix,
                    digits=self.digits, pair=self.expand())


def decode(word):
    """Compute the meaning from the letters alone. Aliases are allowed."""
    if not re.fullmatch(r"[a-zA-Z]{3,}[dlDL]", word):
        raise ValueError("need at least three ASCII letters followed by d or l")
    word = word.lower()
    suffix = word[-1]
    base = len(TABLE[suffix][2])
    slots = [0, 0, 0]
    for i, ch in enumerate(word[:-1]):
        # First three letters fill the slots. Further letters add to the
        # right, middle, left slots in that repeating order.
        j = i if i < 3 else 2 - (i - 3) % 3
        slots[j] = (slots[j] + ord(ch) - ord("a")) % base
    return Snapshot(suffix, tuple(slots))


def encode(entity, camera, sensor, goal):
    for suffix, (name, _, values, _, _) in TABLE.items():
        if name == entity:
            if any(v not in values for v in (camera, sensor, goal)):
                raise ValueError(f"{entity} values must be drawn from {values}")
            return Snapshot(suffix, tuple(values.index(v) for v in (camera, sensor, goal)))
    raise ValueError("expected door or lamp")


def from_number(n):
    """Reconstruct a snapshot from one of 91 non-text symbols."""
    if type(n) is not int or not 0 <= n <= 90:
        raise ValueError("expected an integer from 0 to 90")
    suffix = "d" if n < 27 else "l"
    _, _, values, offset, _ = TABLE[suffix]
    b = len(values)
    q, z = divmod(n - offset, b)
    x, y = divmod(q, b)
    return Snapshot(suffix, (x, y, z))


def sentence(text):
    """Explicit second reading of one sentence. Only canonical endings count."""
    m = re.search(r"(?<![\w'-])([A-Za-z]+)[.!?]?\s*$", text)
    if not m or m[1].lower() not in {w.lower() for w in DOOR + LAMP}:
        raise ValueError("no recognized final word")
    return decode(m[1])


def test():
    seen = set()
    for suffix, (name, _, vals, _, words) in TABLE.items():
        if len(words) != len(vals) ** 3:
            raise AssertionError(name)
        for values in product(vals, repeat=3):
            s = encode(name, *values)
            if not (s.suffix == suffix and decode(s.word) == s
                    and from_number(s.number) == s and sentence("Example " + s.word + ".") == s):
                raise AssertionError(s)
            seen.add(s.number)
    if seen != set(range(91)):
        raise AssertionError("code space")
    if sentence("The crowd went wild.").digits != (1, 2, 2):
        raise AssertionError("door")
    if sentence("She signed her will.").digits != (2, 0, 3):
        raise AssertionError("lamp")
    if decode("bccd") != decode("wild"):
        raise AssertionError("alias")
    for fn, arg in [(decode, "ad"), (decode, "122d"), (decode, "wave"),
                    (from_number, -1), (from_number, 91), (sentence, "No code here.")]:
        try:
            fn(arg)
        except ValueError:
            continue
        raise AssertionError(arg)
    print("All 91 snapshots passed, including word and number round trips.")
    print("Sentence examples, alias and six rejection checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action")
    enc = sub.add_parser("encode")
    for name in ("entity", "camera", "sensor", "goal"):
        enc.add_argument(name)
    sub.add_parser("decode").add_argument("words", nargs="+")
    sub.add_parser("sentence").add_argument("text")
    sub.add_parser("number").add_argument("n", type=int)
    sub.add_parser("table")
    sub.add_parser("test")
    args = parser.parse_args()
    try:
        if args.action == "test":
            test()
        elif args.action == "table":
            print(json.dumps([from_number(n).as_dict() for n in range(91)]))
        elif args.action == "number":
            print(json.dumps(from_number(args.n).as_dict()))
        elif args.action == "encode":
            print(encode(args.entity, args.camera, args.sensor, args.goal).word)
        elif args.action == "decode":
            print("\n\n".join(decode(w).expand() for w in args.words))
        elif args.action == "sentence":
            print(sentence(args.text).expand())
        else:
            for line in ("The crowd went wild.", "She signed her will."):
                s = sentence(line)
                print(line, s.word, s.digits, s.expand(), sep="\n")
                print()
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
