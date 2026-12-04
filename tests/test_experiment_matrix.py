from pathlib import Path

import yaml


def test_experiment_matrix_is_a_controlled_four_arm_comparison():
    path = Path(__file__).parents[1] / "configs" / "experiment-matrix.yaml"
    matrix = yaml.safe_load(path.read_text())
    experiments = matrix["experiments"]

    assert [experiment["id"] for experiment in experiments] == [
        "ppo-baseline",
        "sac-baseline",
        "sac-her",
        "sac-her-ai-curriculum",
    ]
    assert matrix["evaluation"]["episodes"] > 0
    assert matrix["evaluation"]["seed_set"]
    assert experiments[1]["algorithm"] == experiments[2]["algorithm"] == experiments[3]["algorithm"]
    assert not experiments[1]["hindsight_replay"]
    assert experiments[2]["hindsight_replay"]
    assert experiments[3]["hindsight_replay"]
    assert experiments[3]["require_single_major_change"]
    assert experiments[3]["require_held_out_improvement"]
