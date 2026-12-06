# P13: Swarm Coordination

## What Problem Are You Solving?

Adding workers gives the harness more proposals to choose from. Coordination decides what those workers know about each other's attempts and who decides what to try next.

1. Run one round alone to learn how a proposal becomes an accepted patch.
2. Give three workers the same planner and compare two rounds with each of three coordination setups.
3. Use quality, time, and model usage to decide whether the next round is worth doing.

A good round leaves behind an accepted policy, a record of why it changed, and an independent way to score it.

## Start With These Files

| File | Purpose |
| --- | --- |
| `planner.py` | Synthetic case generator, eight editable functions, fixed decoder, and exact solver |
| `bench.py` | Same planner benchmark used in the swarm writeup, with an offline scoring CLI |
| `starter/run_round.py` | Implement the decision gate for accepting ordered proposals |
| `solution/run_round.py` | Reference gate and decision outcomes |
| `solution/README.md` | Reference results and what the original comparison can establish |

This lab builds on [P04: Decomposition](../p04-decomposition/) and [P11: Subagents](../p11-subagents/). Use Python 3.10 or newer. The starter and scorer need no package installs or model credentials. Use Agent Canvas and your preferred model profile for the live exercise. If your deployment exposes Factory Worklogs, use a separate Worklog for each eligible run. A local JSONL record works for the same learning exercise if you manually pass the notes into worker conversations.

## The task

Improve a fulfillment planner that assigns orders to depots while respecting capacity and eligibility. An independent solver can compute the best possible margin for each case. Agents may propose replacements for any of the eight supplied functions. Ranking functions return integers, and search functions return each order ID exactly once. The planner can decode at most 25 candidate plans per case.

Use 12 development cases for patch selection and a fresh seed for 48 held-out cases. The harness should use the held-out cases after all candidate snapshots are frozen. Keep the seed and exact evaluator out of the agent workspace. Execute model-generated functions in an isolated evaluator with resource limits and without credentials. Run the commands below only with code you trust or inside that evaluator.

## Start With The Baseline, Then Change Coordination

Run a solo practice round before comparing teams. Record what the worker attempted and what the grader accepted. For the comparison, start each team at the same starter code, with the same model, three workers, two rounds, and one proposal slot per worker per round.

| Setup | Before the final proposal |
| --- | --- |
| Coordinator only | A lead assigns work and gives private feedback in each round. |
| Worklog + limited lead | Workers share notes and exchange addressed messages. A lead gives guidance at one checkpoint in round one. |
| Worker-led Worklog | Workers choose their tasks and coordinate using the same note and message formats. |

In a Worklog condition, start with an empty board and reuse it across that run's two rounds. A worker leaves a finding or addresses a message to a peer. Record the round, the writer, the topic, and the recipient when there is one. Return addressed messages and relevant previous notes before asking for the final proposal. Keep stable entry references if you want to ask which notes a proposal used.

## Run It And Collect Metrics

From the project directory, generate the starter and module contracts.

```sh
python3 bench.py smoke
python3 bench.py starter > starter-policy.json
python3 bench.py contracts > module-contracts.json
python3 bench.py dev --policy starter-policy.json
```

Give each worker the current policy and the contracts for the functions it can change. Ask for one complete replacement function, one short finding, and an optional message to a peer when the setup permits it. Copy only final patch proposals into a JSONL file, one object per worker in a fixed slot order. Each object has `intent`, the function name, and `source`, the full Python function as a JSON string.

Implement the gate in `starter/run_round.py`. Reject a patch if any development case drops below 85% of its previous margin. Otherwise, accept it only when total development margin increases. Apply this gate against the latest accepted state, and save a new policy file after each round. Use a separate results directory per setup.

```sh
python3 starter/run_round.py --policy starter-policy.json \
  --proposals round-1-proposals.jsonl --output round-1-policy.json
python3 starter/run_round.py --policy round-1-policy.json \
  --proposals round-2-proposals.jsonl --output round-2-policy.json
```

Before starting the comparison, choose one private holdout seed. After every setup has completed both rounds, substitute your integer for `HOLDOUT_SEED` and run the same command on the starter and each frozen snapshot.

```sh
python3 bench.py score --policy round-2-policy.json --holdout-seed HOLDOUT_SEED
```

## Record The Results

| Setup | Round | Exact cases out of 48 | Mean optimal margin | Patches accepted | Cumulative tokens | Elapsed time |
| --- | --- | --- | --- | --- | --- | --- |
| Coordinator only | 1 | | | | | |
| Coordinator only | 2 | | | | | |
| Worklog + limited lead | 1 | | | | | |
| Worklog + limited lead | 2 | | | | | |
| Worker-led Worklog | 1 | | | | | |
| Worker-led Worklog | 2 | | | | | |

Use reported model usage where available and include lead calls. If a checkpoint fails, record that alongside the score. For a follow-up, choose either a wider team or one more round and name what you held constant.

<details>
<summary>References</summary>

- [Hugging Face swarm experiment](https://huggingface.co/blog/training-swarms)
- [Agent Canvas overview](https://github.com/OpenHands/docs/blob/main/openhands/usage/agent-canvas/overview.mdx)

</details>

## What Students Should Leave With

Keep a coordination policy that states who can assign work, what information goes into the Worklog, when workers receive it, and what evidence justifies another round.
