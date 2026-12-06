"""Reference patch gate for the swarm coordination exercise."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from round_runner import run_cli


def accept(before, after):
    if any(new * 100 < old * 85 for old, new in zip(before, after, strict=True)):
        return 'regression'
    return 'accepted' if sum(after) > sum(before) else 'no-gain'


if __name__ == '__main__':
    run_cli(accept)
