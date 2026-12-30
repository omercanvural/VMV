"""Run one matched pair with the chosen policy, using only the checkpoint and speaker records."""
from verify import individual
from evaluate import DATA, SEEDS, PRICES, readz, agent_from, torch, Path, argparse

@torch.inference_mode()
def demo(pair, seed, price, root):
    model = agent_from(root / str(seed), price)
    cases = readz(DATA / 'paired.gz')
    print(f'Pair {pair}   seed {seed}   policy {price}')
    for name, case in zip('AB', cases[2*pair-2:2*pair]):
        result, turns = individual(model, case)
        print(name, 'values', case['values'], 'exchanges', ' '.join(turns) or 'none',
              'output', result or 'invalid', 'target', case['target'],
              'pass' if result == case['target'] else 'fail')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path('runs'))
    p.add_argument('--seed', type=int, choices=SEEDS, default=2401)
    p.add_argument('--price', choices=PRICES, default='base')
    p.add_argument('--pair', type=int, choices=range(1,73), default=9)
    demo(**vars(p.parse_args()))
