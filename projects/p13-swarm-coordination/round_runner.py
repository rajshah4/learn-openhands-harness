"""Read ordered worker proposals and save the accepted policy for a round."""
import argparse
import json
from pathlib import Path

from planner import BASE, TARGETS, dev_score


def run_cli(accept):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--policy', type=Path, required=True)
    parser.add_argument('--proposals', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    policy = json.loads(args.policy.read_text())
    if set(policy) != set(BASE):
        parser.error('the policy must define the same eight functions as the starter')
    if args.output.resolve() in (args.policy.resolve(), args.proposals.resolve()):
        parser.error('choose a separate file for the next policy')
    lines = args.proposals.read_text().splitlines()
    proposals = [json.loads(line) for line in lines if line.strip()]
    for proposal in proposals:
        if not isinstance(proposal, dict) or proposal.get('intent') not in TARGETS:
            parser.error('each proposal needs a valid intent')
        if not isinstance(proposal.get('source'), str):
            parser.error('each proposal needs a Python function in source')
    rows = []
    before = dev_score(policy)
    for slot, proposal in enumerate(proposals, 1):
        intent = proposal['intent']
        revised = dict(policy, **{intent: proposal['source']})
        if revised == policy:
            outcome = 'unchanged'
        else:
            try:
                after = dev_score(revised)
            except (ArithmeticError, ValueError, TypeError, LookupError, NameError):
                outcome = 'invalid'
            else:
                outcome = accept(before, after)
                if outcome == 'accepted':
                    policy, before = revised, after
        rows.append({'slot': slot, 'intent': intent, 'outcome': outcome})
    with args.output.open('x') as file:
        json.dump(policy, file, indent=2)
        file.write('\n')
    print(json.dumps({'proposals': rows, 'development_margin': sum(before)}, indent=2))
