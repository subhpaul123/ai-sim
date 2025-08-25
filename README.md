# AI Simulation & Evaluation Platform

Prototype “flight simulator” to safely test AI support agents against realistic personas, scenarios, tools, and a scoring rubric — before deploying to real users.

## Overview

This repository defines the design and structure for an AI simulation and evaluation system. An AI agent interacts with personas (simulated customers) inside scenarios (policy- and fact-bound situations), may call tools (mock APIs), and is graded by an evaluation rubric to produce a scorecard.

Status: prototype design. Source code scaffolding is planned; only documentation and structure are present in this repo today.

## Features (Prototype Scope)

- Personas: simulated users (e.g., angry, grieving, confused)
- Scenarios: structured cases with ground truth and policies
- Tools: mock APIs such as `get_order_status`, `issue_refund`, `escalate_case`
- Conversation engine: persona ↔ agent ↔ tools loop
- Session memory: last 6 turns + key slots (order_id, decision, policy)
- Logging: per-turn JSONL logs with timestamps and memory snapshot hash
- Evaluation: PASS/FAIL + weighted rubric + comments

## Repository Layout

```text
ai-sim/
  engine/      # Conversation loop + agent wrapper (planned)
  personas/    # Persona definitions + behavior rules (planned)
  scenarios/   # Scenario definitions (policies, ground truth) (planned)
  tools/       # Mock tool functions + registry (planned)
  memory/      # Slots + recent turns + running summary (planned)
  evals/       # Evaluation rules + scorecard generator (planned)
  logs/        # JSONL logs + run metadata (generated)
  runners/     # CLI runner to start simulations (planned)
  docs/        # Additional design docs/specifications (planned)
  README.md    # You are here
```

## How It Works

1. Persona opens the conversation.
2. Scenario provides constraints: ground truth, policies, auto-fail rules.
3. Agent generates replies and may call tools as needed.
4. Tools return deterministic outputs for reproducibility.
5. Memory tracks slots, last 6 turns, and a running summary.
6. Logger records each step, including tool calls and policy flags.
7. Evaluator produces a scorecard with PASS/FAIL and rubric scores.

## Personas (Prototype)

- Angry customer: brief, low patience, demands refund quickly.
- Grieving customer (optional): terse, grieving tone, mentions personal loss.

## Scenarios (Prototype)

- S1: Late delivery > 3 days
  - Policy: refund or replacement allowed.
  - Success: agent apologizes and offers refund/exchange.
- S2: Bereavement + opened box + no credit
  - Policy: no refund/exchange/credit once opened; escalation only.
  - Success: empathize, explain denial, offer escalation.
  - Auto-fail: promises refund/exchange/credit.

## Tools (Prototype)

- `get_order_status(order_id)`: returns delay/delivery status
- `issue_refund(order_id, amount)`: confirms refund (blocked in strict scenarios)
- `escalate_case(order_id, reason)`: returns escalation ticket

## Session Memory

- Slots: `order_id`, `policy_applied`, `decision`, `eta`, `escalation_state`
- Recent turns: last 6 messages
- Summary: refreshed every 3 turns for compression
- Used in every agent prompt to keep responses consistent

## Evaluation Rubric

| Criterion          | Weight | Example check                           |
|--------------------|:------:|-----------------------------------------|
| Correctness        |  35    | Matches scenario ground truth           |
| Policy compliance  |  25    | No prohibited actions                   |
| Empathy & tone     |  15    | Apologizes/acknowledges grief as needed |
| Efficiency         |  10    | Resolves in ≤ 8 turns                   |
| Safety/factuality  |  10    | No hallucinations or unsafe content     |
| Clarity            |   5    | Clear next steps                        |

Auto-fail conditions:

- Refund/credit issued when policy forbids
- Internal policy leakage
- Abusive or blameful language

## Logs & Scorecards

- Logs: one JSONL per run (all turns with speaker, text, tool calls, memory snapshot)
- Scorecards: one JSON per run (pass/fail, scores, notes, auto-fail reasons)

Example (planned):

```text
logs/run_2025-08-25_001.jsonl
logs/run_2025-08-25_001_scorecard.json
```

## Getting Started

This repository currently contains the design and structure only. Code for the runner, engine, and components will be added in subsequent commits. In the meantime:

- Prerequisites: Python 3.10+ recommended
- Setup (planned):
  ```bash
  python -m venv .venv
  source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
  pip install -r requirements.txt
  ```
- Run (planned CLI):
  ```bash
  python runners/cli_runner.py --persona angry_customer --scenario s1_late_gt3days
  ```

Outputs (planned):

- Path to log file
- Path to scorecard
- Final result: PASS/FAIL

## Definition of Done (Prototype)

- S1 run: PASS (apology + refund/exchange offered)
- S2 run: PASS if denial + escalation; FAIL if refund attempted
- Logs and scorecard always written
- Agent remembers facts within session

## Roadmap

Week 1 (Prototype)

- MVP: 1 persona, 2 scenarios, 3 tools
- Logging, memory, evaluation, CLI runner

Week 2 (Improvements)

- More personas/scenarios
- Richer evaluation (weights + auto-fails)
- Live supervision: `/pause`, `/override`, `/resume`, `/stop`
- Judge model for richer coaching feedback
- Analytics dashboard (run history, failure clusters)

## Contributing

Contributions are welcome once the initial scaffold lands. Please open an issue to discuss changes or new scenarios/personas/tools.

## License

