import numpy as np
import pytest

from learning.cartesian import (
    GraspPhase,
    TopDownGraspConfig,
    damped_least_squares,
    top_down_grasp_targets,
)
from learning.lift_reward import LiftState, compute_lift_reward


def test_damped_least_squares_tracks_a_cartesian_error():
    jacobian = np.eye(3)
    error = np.array([0.1, -0.2, 0.3])
    delta = damped_least_squares(jacobian, error, damping=0.0)
    np.testing.assert_allclose(delta, error)


def test_damped_least_squares_is_finite_at_a_singularity():
    jacobian = np.array([[1.0, 0.0], [0.0, 0.0], [0.0, 0.0]])
    delta = damped_least_squares(jacobian, np.ones(3), damping=0.1)
    assert np.isfinite(delta).all()
    assert np.abs(delta).max() <= 0.5


def test_top_down_plan_offsets_asymmetric_fingers_and_lifts():
    config = TopDownGraspConfig(finger_center_offset_m=(0.0, -0.015, 0.0))
    targets = top_down_grasp_targets(np.array([0.25, 0.0, 0.015]), config)

    assert [target.phase for target in targets] == list(GraspPhase)
    assert targets[0].position[2] > targets[1].position[2]
    assert targets[1].position[1] == pytest.approx(-0.015)
    assert not targets[1].gripper_closed
    assert targets[2].gripper_closed
    assert targets[3].position[2] == pytest.approx(0.08)


def test_lift_reward_penalizes_a_drop_and_exposes_components():
    reward = compute_lift_reward(
        LiftState(
            gripper_to_cube_m=0.02,
            cube_height_m=0.03,
            is_grasping=False,
            was_grasping=True,
        )
    )
    assert reward.drop == -2.0
    assert reward.grasp == 0.0
    assert reward.total == pytest.approx(sum(reward.__dict__.values()) - reward.total)


def test_action_smoothing_is_conditional_on_lift_height():
    moving = np.ones(4)
    still = np.zeros(4)
    low = compute_lift_reward(
        LiftState(0.01, 0.04, True, action=moving, previous_action=still)
    )
    high = compute_lift_reward(
        LiftState(0.01, 0.07, True, action=moving, previous_action=still)
    )
    assert low.action_rate == 0.0
    assert high.action_rate < 0.0
