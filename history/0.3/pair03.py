#!/usr/bin/env python3
"""Pair 0.3 | A toy experiment in learning, extending and teaching signals.

Requires Python 3.9+ and NumPy. No pretrained weights or network access.
  python pair03.py                     # 100 runs, starting at seed 1000
  python pair03.py --runs 5            # quick replication
  python pair03.py --example 0 4 4     # a new scene, three zero-based values
  python pair03.py --json result.json  # save per-run metrics and first-run signals

The numbers used to specify or print scenes are for human inspection. A learner
sees three groups of six indicator channels. Only 24 high/low activations pass
from a speaker to a listener. All agents share the same input and output layout.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import argparse
import copy
import itertools
import json
import numpy as np

AXES, VALUES, OLD, WIDTH = 3, 6, 4, 24
DIM = AXES * VALUES
# The scene ID is only an index into the synthetic dataset, never a network input.
SCENES = np.array(list(itertools.product(range(VALUES), repeat=AXES)))
INPUT = np.eye(VALUES)[SCENES].reshape(-1, DIM)
ADDED = (SCENES >= OLD).sum(axis=1)
BASE = np.flatnonzero(ADDED == 0)
SINGLE = np.flatnonzero(ADDED == 1)
TEST = np.flatnonzero(ADDED >= 2)
OLD_UNITS = np.arange(DIM) % VALUES < OLD
# For each new attribute value, split its 16 contexts into four balanced groups.
# Each group covers all four familiar values on each of the two other axes.
GROUP = np.full(len(SCENES), -1)
for i in SINGLE:
    u, v = SCENES[i, SCENES[i] < OLD]
    GROUP[i] = (u - v) % OLD
FEW = np.flatnonzero(GROUP == 0)
FIRST = np.flatnonzero((GROUP == 0) | (GROUP == 1))
SECOND = np.flatnonzero((GROUP == 2) | (GROUP == 3))


class Learner:
    def __init__(self, rng):
        self.speaker = rng.normal(0, 0.4, (DIM, WIDTH))
        self.listener = rng.normal(0, 0.1, (WIDTH, DIM))

    @staticmethod
    def quantize(x):
        return np.where(x >= 0, 1.0, -1.0)

    def send(self, ids):
        return self.quantize(INPUT[ids] @ self.speaker)

    def interpret(self, messages):
        return (messages @ self.listener).reshape(-1, AXES, VALUES).argmax(2)

    def train(self, ids, teacher=None, extending=False):
        """No teacher means invent signals by optimizing self-reconstruction.

        With a teacher, the learner sees only demonstrations of scenes and hard
        signals. It fits both directions independently. No teacher weights pass.
        On extension, retain old speaker rows and listener columns. Rehearse old
        scenes so new output classes have to compete with known classes.
        """
        if np.any(ADDED[ids] >= 2):
            raise ValueError("Test scene in training")
        x = INPUT[ids]
        demos = None if teacher is None else teacher.send(ids)
        active = (~OLD_UNITS if extending else OLD_UNITS)[:, None]
        params = (self.speaker, self.listener)
        m, v = [0., 0.], [0., 0.]
        for t in range(1, 81):
            z = x @ self.speaker
            signal = self.quantize(z) if demos is None else demos
            logits = signal @ self.listener
            if not extending:
                logits[:, ~OLD_UNITS] = -1e3
            logits = logits.reshape(-1, AXES, VALUES)
            p = np.exp(logits - logits.max(2, keepdims=True))
            # Three categorical cross-entropies.
            error = ((p / p.sum(2, keepdims=True)).reshape(x.shape) - x) / len(x)
            listen_grad = (signal.T @ error + .0005 * self.listener) * active.T
            if demos is None:
                # Straight-through estimator for the binary channel.
                back = (error @ self.listener.T) * (1 - np.tanh(z)**2)
            else:
                # Fit each observed binary channel with a logistic loss.
                back = (np.tanh(z) - demos) / len(x)
            speak_grad = (x.T @ back + .0005 * self.speaker) * active
            # Full-batch Adam, with a fresh optimizer per phase.
            for j, g in enumerate((speak_grad, listen_grad)):
                m[j] = .9 * m[j] + .1 * g
                v[j] = .99 * v[j] + .01 * g**2
                params[j][:] -= .045 * (m[j] / (1 - .9**t)) / (
                    np.sqrt(v[j] / (1 - .99**t)) + 1e-8)


def exact(speaker, listener, ids):
    recovered = listener.interpret(speaker.send(ids))
    return float((recovered == SCENES[ids]).all(axis=1).mean())


def novel_fraction(speaker, ids):
    old = {tuple(msg) for msg in speaker.send(BASE)}
    new = {tuple(msg) for msg in speaker.send(ids)}
    return len(new - old) / len(ids)


def trial(seed):
    rng = np.random.default_rng(seed)
    founder, a, b, c = (Learner(rng) for _ in range(4))
    founder.train(BASE)
    for pupil in (a, b, c):
        pupil.train(BASE, founder)
    # Exact copies of B at the end of its basic education support paired controls.
    independent, fewer = copy.deepcopy(b), copy.deepcopy(b)
    metrics = {"basic_A_to_B": exact(a, b, BASE)}
    extension = np.r_[BASE, SINGLE]
    a.train(extension, extending=True)
    independent.train(extension, extending=True)
    metrics["untaught_B"] = exact(a, b, TEST)
    fewer.train(np.r_[BASE, FEW], a, extending=True)
    b.train(np.r_[BASE, FIRST], a, extending=True)
    # C's 48 extension demonstrations come from B on scenes B never practiced.
    c.train(np.r_[BASE, SECOND], b, extending=True)
    agree = a.send(TEST) == b.send(TEST)
    separate = a.send(TEST) == independent.send(TEST)
    understood = (b.interpret(a.send(TEST)) == SCENES[TEST]).all(1)
    metrics.update({
        "A_B_differ_but_understood": float((~agree.all(axis=1) & understood).mean()),
        "A_B_same_signal": float(agree.all(axis=1).mean()),
        "A_B_matching_channels": float(agree.mean()),
        "A_indep_same_signal": float(separate.all(axis=1).mean()),
        "A_indep_matching_channels": float(separate.mean()),
        "A_self_on_practice": exact(a, a, SINGLE),
        "distinct_new_signals": novel_fraction(a, SINGLE),
        "A_self_on_novel": exact(a, a, TEST),
        "independent_self_on_novel": exact(independent, independent, TEST),
        "independent_reads_A": exact(a, independent, TEST),
        "B_reads_A_after_24": exact(a, fewer, TEST),
        "B_reads_A_after_48": exact(a, b, TEST),
        "C_reads_A_via_B": exact(a, c, TEST),
        "C_reads_B": exact(b, c, TEST),
        "B_reads_A_familiar": exact(a, b, BASE),
        "C_reads_A_familiar": exact(a, c, BASE),
        "B_reads_A_other_48": exact(a, b, SECOND),
        "B_reads_A_two_new": exact(a, b, np.flatnonzero(ADDED == 2)),
        "B_reads_A_three_new": exact(a, b, np.flatnonzero(ADDED == 3)),
    })
    return metrics, (a, b, c, independent)


def inspect(nets, i):
    a, b, c, independent = nets
    msg = a.send([i])
    return dict(scene=SCENES[i].tolist(), a_signal=msg[0].astype(int).tolist(),
                b_signal=b.send([i])[0].astype(int).tolist(),
                independent_signal=independent.send([i])[0].astype(int).tolist(),
                readings_of_a={name: net.interpret(msg)[0].tolist() for name, net in
                               zip(("A", "B", "C", "independent"), nets)})


def validate():
    assert tuple(map(len, (BASE, SINGLE, TEST, FEW, FIRST, SECOND))) == (64, 96, 56, 24, 48, 48)
    assert not np.intersect1d(FIRST, SECOND).size
    assert np.array_equal(np.union1d(FIRST, SECOND), SINGLE)
    assert set(FEW).issubset(set(FIRST))
    for inds in [FEW, FIRST, SECOND]:
        counts = INPUT[inds].sum(0)
        assert np.all(counts[~OLD_UNITS] == len(inds) / 6)
    assert np.array_equal(np.sort(np.r_[BASE, SINGLE, TEST]), np.arange(216))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", type=int, default=1000)
    p.add_argument("--runs", type=int, default=100)
    p.add_argument("--json", metavar="PATH", help="save detailed machine-readable results")
    p.add_argument("--example", type=int, nargs=3, metavar=("X", "Y", "Z"))
    args = p.parse_args()
    if args.runs <= 0 or args.start < 0:
        p.error("Use positive runs and a nonnegative seed")
    validate()
    if args.example is not None:
        if any(not 0 <= x < VALUES for x in args.example):
            p.error("Each value must be between 0 and 5")
        _, nets = trial(args.start)
        idx = np.flatnonzero((SCENES == args.example).all(1))[0]
        print(json.dumps(inspect(nets, idx), indent=2))
        return
    results = []
    for offset in range(args.runs):
        scores, nets = trial(args.start + offset)
        if offset == 0:
            sample = [inspect(nets, i) for i in TEST]
        results.append(scores)
    print(f"{args.runs} runs from seed {args.start}, {len(TEST)} held-out combinations per run")
    print(f"{'Measure':<32} {'Mean':>9} {'Run SD':>10}")
    summary = {}
    for k in results[0]:
        vals = np.array([row[k] for row in results])
        avg, sd = float(vals.mean()), float(vals.std())
        summary[k] = {"mean": avg, "sd": sd}
        print(f"{k:<32} {avg:9.2%} {sd:10.2%}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(dict(start=args.start, width=WIDTH, runs=results, summary=summary,
                           examples_from_first_run=sample, numpy=np.__version__), f, indent=2)


if __name__ == "__main__":
    main()
