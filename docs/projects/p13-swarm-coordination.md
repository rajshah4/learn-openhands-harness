# P13: Swarm Coordination

## What You Do

Run a Python planner benchmark with three agents for two rounds. Compare a coordinator every round, one lead checkpoint with a shared Worklog, and a Worklog the workers use to coordinate on their own. Score each frozen policy with the same 48 held-out cases, then compare quality, elapsed time, and reported model usage.

## Harness Mechanism

A round starts from accepted code. Workers propose patches, receive feedback or relevant notes, and revise. The same deterministic gate checks candidate code in each setup. A Factory Worklog can hold findings and addressed messages across rounds. The same exercise also works with a local notebook and manual handoffs.

## Open First

- [Exercise and exact commands](https://github.com/rajshah4/learn-openhands-harness/tree/main/projects/p13-swarm-coordination)
- [Starter patch gate](https://github.com/rajshah4/learn-openhands-harness/blob/main/projects/p13-swarm-coordination/starter/run_round.py)
- [Solution brief and reference results](https://github.com/rajshah4/learn-openhands-harness/blob/main/projects/p13-swarm-coordination/solution/README.md)

## Keep

A coordination policy that specifies who makes decisions, what workers hand off, and how the harness measures what the next round bought.
