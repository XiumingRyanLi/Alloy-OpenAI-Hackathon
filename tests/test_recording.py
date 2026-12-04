import math

import pytest

from so101.recording import KEYS, dof_indices, from_sim, joint_values, to_sim


def test_joint_mapping_and_units_round_trip():
    names = ["Jaw", "Wrist_Roll", "Wrist_Pitch", "Elbow", "Pitch", "Rotation"]
    assert dof_indices(names) == [5, 4, 3, 2, 1, 0]
    lower = [-math.pi] * 5 + [0.1]
    upper = [math.pi] * 5 + [1.1]
    values = dict(zip(KEYS, [30, -45, 90, 0, 10, 50], strict=True))
    simulated = to_sim(values, lower, upper)
    assert simulated[-1] == pytest.approx(0.6)
    assert from_sim(simulated, lower, upper) == pytest.approx(values)


def test_invalid_gripper_and_out_of_range_joint_are_rejected():
    values = dict.fromkeys(KEYS, 0)
    values["gripper.pos"] = 101
    with pytest.raises(ValueError, match="between 0 and 100"):
        joint_values(values)

    values["gripper.pos"] = 50
    values["shoulder_pan.pos"] = 190
    with pytest.raises(ValueError, match="outside"):
        to_sim(values, [-math.pi] * 6, [math.pi] * 6)
