# Hackathon preparation

## Objective

Be ready to turn a newly revealed robotics challenge into a reproducible learning experiment without
pre-committing to one task. A good submission must show improvement from failed attempts, not merely
scripted motion.

## Responsibilities

| Component | Responsibility |
| --- | --- |
| Supplied assets | Robot, workcell, objects, and mechanisms |
| Isaac Sim | Physics, contacts, sensors, rendering, and evaluation rollouts |
| Isaac Lab project | Vectorized environments, resets, randomization, and training integration |
| Antioch | Cloud GPU sessions, run identity, artifacts, metrics, and streamed review |
| Alloy | Mission storage, telemetry/recording queries, comparisons, and failure investigation |
| OpenAI agent | Evidence-backed hypotheses, controlled interventions, and result synthesis |
| This repository | Task contracts, failure labels, HER, experiment protocol, and proven SO-101 checks |

The current Antioch project is an Isaac Sim validation project. Create the event's Isaac Lab 3.0
project separately so its engine and dependencies can be pinned without destabilizing these checks.

## Task contract

Implement every revealed task with:

```text
observation       robot/task state that is not itself the goal
achieved_goal     outcome reached by the current state
desired_goal      outcome requested for this episode
action            bounded command accepted by the controller
compute_reward    vectorized reward from achieved and desired goals
is_success        strict physical success test
failure_reason    diagnostic label; never part of the reward by accident
reset             randomized but valid starting state
```

Begin with privileged simulator state. Add cameras only after the control and learning loop is proven.

## Training comparison

Run the same environment and evaluation seeds with:

1. PPO as a reliable GPU-parallel baseline.
2. SAC as the off-policy baseline.
3. SAC plus future-goal HER.
4. SAC plus HER and an AI-selected curriculum based on Alloy evidence.

HER must retain the original failed transitions. Relabelled copies use achieved future states as
alternate desired goals and recompute reward through the environment's real reward function.
The fourth arm must differ from the third by one declared curriculum
intervention; do not silently change reward, observations, budget, or success
geometry at the same time. See `configs/experiment-matrix.yaml`.

## Curriculum

1. Begin near the goal with generous tolerance.
2. Expand reset randomization after success exceeds the configured threshold.
3. Tighten tolerances.
4. Introduce contact, grasping, or orientation complexity.
5. Randomize mass, friction, latency, and sensor noise.
6. Evaluate on held-out seeds and ranges wider than training.

## SO-101 grasp-and-lift baseline

The `learning/cartesian.py` and `learning/lift_reward.py` modules port the
portable parts of the published `pick-101` result. For an Isaac Lab task:

1. Resolve the TCP by the asset's `gripperframe` equivalent; visualize both the
   measured TCP and commanded target before training.
2. Use Cartesian delta XYZ plus gripper as the action space, backed by a damped
   Jacobian solve and explicit joint/workspace limits.
3. Script a valid reset as approach, descend, contact-based close and lift.
4. Compensate for the fixed/moving-finger asymmetry. Treat the configured 15 mm
   offset as an initial value to calibrate, not an asset-independent truth.
5. Detect a grasp using named contact sensors on both fingers. Avoid numeric
   geometry IDs, which change when an asset is edited.
6. If mesh contact is unstable, add small invisible primitive colliders at the
   finger pads and validate that their scale and pose match the visual mesh.
7. Log every reward component. Keep action-rate smoothing conditional on the
   late lift/hold phase so the easiest strategy is not to remain still.

The values in `configs/so101-lift-prep.yaml` are starting points. The selected USD
asset remains authoritative for scale, frames, joint limits and collision
geometry.

## Failure analysis

Record one terminal category per unsuccessful episode:

- `timeout`
- `collision`
- `dropped_object`
- `missed_target`
- `bad_orientation`
- `excess_force`
- `joint_limit`
- `unstable_motion`
- `unknown`

Use failure frequencies to select curriculum resets. Do not change the success definition between
algorithms or between the before/after evaluation.

## Required artifacts

Each training experiment should export:

```text
checkpoint.pt
resolved-config.yaml
training-metrics.jsonl
evaluation-summary.json
failure-analysis.json
evaluation-video.mp4
```

Keep model version, asset version, seed, observation/action conventions, reward definition, and commit
SHA in every evaluation summary.

## Hackathon-day sequence

1. Identify robot, task, inputs, success geometry, time limit, and safety limits.
2. Load assets and validate joint names, limits, scale, collision, and stable reset.
3. Make one scripted rollout reach success to prove the task is physically achievable.
4. Implement vectorized reset and strict evaluation.
5. Train PPO and SAC baselines briefly.
6. Enable HER only after goal/reward unit tests pass.
7. Upload or connect evaluation missions to Alloy and investigate the dominant failure cluster.
8. Use the Robot Learning Scientist skill to propose one evidence-backed curriculum change.
9. Run the fourth experiment on the frozen evaluation protocol and accept or reject it.
10. Record before/after videos, metrics, mission/run IDs, and the experiment decision.
11. Attempt sim-to-real only after physical calibration and a low-speed guarded rollout.
