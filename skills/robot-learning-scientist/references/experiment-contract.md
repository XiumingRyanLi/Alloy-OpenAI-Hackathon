# Experiment contract

Use this contract for both proposed and completed experiments. JSON is preferred
so another agent or evaluation script can consume it.

## Proposal

```json
{
  "task": "block_insertion",
  "baseline_run_id": "RUN_ID",
  "observation": "42 of 69 failures contact the right rim before insertion",
  "evidence": [
    {
      "mission_id": "MISSION_ID",
      "time_window_s": [3.1, 3.4],
      "signals": ["wrist_yaw_error_deg", "right_rim_contact_force_n"],
      "finding": "Yaw error exceeded 8 degrees before the force spike"
    }
  ],
  "hypothesis": "Insertion begins before wrist yaw settles",
  "intervention": {
    "type": "curriculum",
    "single_major_change": "Increase resets with 5-15 degree yaw error near the opening",
    "config_changes": {
      "reset.yaw_error_range_deg": [5, 15]
    }
  },
  "evaluation": {
    "success_spec_version": "insertion-v1",
    "fixed_seed_set": "held-out-v1",
    "episodes": 100,
    "primary_metric": "success_rate",
    "minimum_improvement": 0.1,
    "safety_metrics": ["peak_contact_force_n", "joint_limit_rate"]
  },
  "missing_evidence": [],
  "simulation_only": true
}
```

## Result

Append:

```json
{
  "candidate_run_id": "RUN_ID",
  "baseline_metrics": {"success_rate": 0.31},
  "candidate_metrics": {"success_rate": 0.74},
  "safety_regression": false,
  "decision": "accept",
  "reason": "Held-out success improved by 0.43 without a safety regression"
}
```

Use `inconclusive` when evidence is missing, protocols differ, confidence
intervals overlap materially, or a safety metric is unavailable. Never fill a
missing mission ID, timestamp, signal, metric, or run ID with an invented value.
