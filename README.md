# Alloy × OpenAI Hackathon

Preparation repository for goal-conditioned robots that learn from failed attempts.

The repository deliberately separates four concerns:

- `sim/`: small, validated Antioch scenarios using a supplied SO-101 asset.
- `learning/`: simulator-independent goal, failure, and HER data contracts.
- `docs/`: the hackathon-day path from a revealed task to training and evaluation.
- `skills/robot-learning-scientist/`: an evidence-driven AI experiment designer.

The current cloud examples use Antioch SDK `0.5.748`, Isaac Sim `6.0.1`, Python `3.12`, and
`robots/so101-follower@v2`. The learning scaffold does **not** assume the final challenge is
pick-and-place, insertion, or even the SO-101.

## Setup

```bash
uv sync --locked
uv run python scripts/setup_project.py
uv run pytest -q
uv run ruff check .
uv run antioch scenario collect
```

`scripts/setup_project.py` creates an ignored `antioch.yaml` with a unique project identity.
Authentication and organization access remain local and are never committed.

## Proven SO-101 cloud checks

Run a quick physics check:

```bash
uv run --no-sync antioch scenario run so101_model_check --no-stream
```

Render a four-second multi-joint animation:

```bash
uv run --no-sync antioch scenario run so101_visual_demo --no-stream
uv run --no-sync antioch scenario download RUN_ID \
  --artifact so101-motion.gif --output outputs/so101-motion.gif
```

Replay a recorded or synthetic joint trace through physics:

```bash
uv run --no-sync antioch session new
uv run --no-sync antioch service cp --session SESSION_ID recording.jsonl \
  sim:/workspace/project/session.jsonl
uv run --no-sync antioch scenario run so101_replay --session SESSION_ID \
  --set recording=session.jsonl --no-stream
```

Always release an idle session after artifacts have been downloaded:

```bash
uv run --no-sync antioch session release SESSION_ID
```

## Learning preparation

The intended first comparison for a sparse, goal-conditioned task is:

1. PPO baseline.
2. SAC baseline.
3. SAC with future-goal Hindsight Experience Replay (HER).
4. SAC with HER and an AI-selected curriculum grounded in Alloy mission evidence.

The task must expose `observation`, `achieved_goal`, `desired_goal`, a vectorized reward function,
strict success geometry, reset randomization, and explicit failure labels. See
[`docs/HACKATHON_PREP.md`](docs/HACKATHON_PREP.md) for the implementation sequence.
The frozen comparison is in `configs/experiment-matrix.yaml`; the full platform
loop is documented in [`docs/AI_LEARNING_LOOP.md`](docs/AI_LEARNING_LOOP.md).

For an SO-101 grasp-and-lift task, the repository also includes portable pieces
adapted from the successful `ggand0/pick-101` MuJoCo work:

- damped least-squares Cartesian control in `learning/cartesian.py`;
- an asymmetric-finger, four-phase top-down grasp plan;
- a decomposed V11-style lift reward in `learning/lift_reward.py`;
- simulator integration values in `configs/so101-lift-prep.yaml`.

These helpers are deliberately simulator-independent. Wire them to the event's
Isaac Lab articulation, named contacts and reset manager rather than importing
the upstream ROCm/MuJoCo environment wholesale. See `THIRD_PARTY_NOTICES.md`.

## Safety and repository hygiene

- Simulation commands never command a physical follower.
- Hardware control must use a separate, explicitly selected entry point and calibration.
- Credentials, `.env` files, Antioch project identity, datasets, checkpoints, USD assets, and run
  outputs are ignored.
- Do not claim sim-to-real readiness from a successful simulated run.
