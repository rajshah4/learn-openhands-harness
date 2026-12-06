"""Run the synthetic planner benchmark without an OpenHands connection."""
import argparse
import json
from pathlib import Path

from planner import BASE, CONTRACT, dev_score, hidden_score, smoke


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('smoke', help='check the starter and exact evaluator')
    commands.add_parser('starter', help='print the editable functions as a JSON policy')
    commands.add_parser('contracts', help='print the contracts workers can use')
    dev = commands.add_parser('dev', help='evaluate only the development cases')
    dev.add_argument('--policy', type=Path)
    score = commands.add_parser('score', help='evaluate one saved policy on held-out cases')
    score.add_argument('--policy', type=Path)
    score.add_argument('--holdout-seed', type=int, required=True)
    args = parser.parse_args()
    if args.command == 'smoke':
        assert smoke()
        print('Planner and oracle smoke test passed.')
        return
    if args.command == 'starter':
        print(json.dumps(BASE, indent=2))
        return

    if args.command == 'contracts':
        print(json.dumps(CONTRACT, indent=2))
        return

    policy = BASE
    if args.policy:
        proposed = json.loads(args.policy.read_text())
        if not isinstance(proposed, dict) or set(proposed) != set(BASE):
            parser.error('the policy must define the same eight functions as the starter')
        policy = proposed
    if args.command == 'dev':
        cases = dev_score(policy)
        print(json.dumps({"cases": cases, "total_margin": sum(cases)}, indent=2))
        return

    values = hidden_score(policy, 0, 48, args.holdout_seed)
    output = {
        'cases': len(values),
        'exact_optima': sum(actual == optimum for actual, optimum in values),
        'mean_optimal_margin': sum(actual / optimum for actual, optimum in values) / len(values),
        'development_margin': sum(dev_score(policy)),
    }
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
