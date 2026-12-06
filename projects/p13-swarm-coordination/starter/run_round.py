"""Implement the patch gate and compare its decisions with the reference."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from round_runner import run_cli


def accept(before, after):
    """Return accepted, no-gain, or regression for two case-score lists."""
    raise NotImplementedError('Implement the development gate from the exercise.')


if __name__ == '__main__':
    run_cli(accept)
