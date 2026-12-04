# AI-guided robot learning loop

## Correct platform roles

| Component | Role |
| --- | --- |
| Supplied robot and assets | The embodiment, workcell, objects, and mechanisms |
| Isaac Sim / Isaac Lab | Physics, sensors, contacts, resets, vectorized environments, and RL |
| Antioch | Cloud GPU execution, run artifacts, replay, rendering, training, and evaluation |
| Alloy | Mission data, logs, telemetry, recordings, search, comparison, and failure investigation |
| OpenAI agent | Hypothesis formation, controlled experiment design, code/config changes, and result synthesis |

An SO-101 model may be part of the hackathon asset collection, but Alloy is not
the SO-101 and is not the simulation engine.

## Novelty

The submission should demonstrate a closed scientific loop rather than an LLM
chat panel:

1. The robot attempts a task in Antioch.
2. Each episode is uploaded to Alloy with telemetry, events, configuration,
   commit SHA, video or keyframes, and the deterministic failure label.
3. Alloy finds recurring patterns across failed and successful missions.
4. The `robot-learning-scientist` agent turns that evidence into one testable
   intervention with a predeclared evaluation threshold.
5. Antioch runs the diagnostic replay, training job, and held-out evaluation.
6. The candidate is accepted or rejected without changing the evaluation rules.
7. Results return to Alloy and become evidence for the next iteration.

## First comparison

Run the matrix in `configs/experiment-matrix.yaml`:

1. PPO baseline.
2. SAC baseline.
3. SAC plus future-goal HER.
4. SAC plus HER plus an AI-selected curriculum based on Alloy evidence.

The fourth arm is the product demonstration: failures are not merely collected;
they select the next distribution of training situations. Keep the comparison
small enough to finish and use equal observation privileges and evaluation
protocols.

## Example: block through a hole

If Alloy finds that failures cluster around right-rim contact while yaw error is
high, the agent may propose increasing resets near the hole with 5-15 degrees
of yaw error. Antioch evaluates that single curriculum change on frozen seeds.
Only a held-out improvement without worse contact force or joint-limit rate is
accepted. The diagnosis, experiment proposal, before/after metrics, and videos
form the judge-facing evidence trail.

## Minimum episode package for Alloy

```text
mission/run ID
commit SHA and resolved configuration
asset and model versions
seed and task success-spec version
actions, joint state, achieved/desired goal
contacts, forces, reward components, terminal failure label
camera timestamps plus selected frames or recording
training/evaluation split marker
```

Prefer MCAP when the event tooling supports it; otherwise start with CSV or
Parquet telemetry plus timestamped video and a JSON summary. Do not block the
learning baseline on a perfect data-export pipeline.
