# Solution Brief

The round runner keeps coordination separate from patch selection. Give every setup the same verifier and fixed proposal order. Once a patch ships, test the next proposal against the updated code, since two individually useful changes can conflict.

Use `solution/run_round.py` in place of the starter when checking your implementation. A development gain tells you which patch the verifier kept. Only the frozen holdout tells you whether it transferred to different cases.

## Reference from the larger experiment

| 24-worker setup | Round 1 exact cases | Round 2 exact cases |
| --- | ---: | ---: |
| Coordinator only | 12/48 | 25/48 |
| Worklog + limited lead | 23/48 | 35/48 |
| Worker-led Worklog | 13/48 | 10/48 |

These results are from one paired run per setup on the original holdout, with the same DeepSeek V4.1 Flash profile. A classroom team with three workers and a new holdout seed will have its own trajectory. In the 24-worker limited-lead condition, 22 of 24 round-two proposals cited a Worklog entry and the lead intervened in round one only. The citation is evidence of use. The held-out score evaluates the resulting code.

In a separate eight-round comparison, a 24-worker limited-lead team held at 36/48 after its first round while a 12-worker worker-led team improved through its eighth round. The stop rule is another harness choice. Report cumulative usage and the quality change attributable to each additional measured round.
