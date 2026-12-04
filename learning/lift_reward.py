"""A testable lift reward adapted from the successful pick-101 V11 design."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class LiftRewardConfig:
    cube_rest_height_m: float = 0.015
    push_down_threshold_m: float = 0.01
    binary_lift_height_m: float = 0.02
    smoothing_start_height_m: float = 0.06
    target_height_m: float = 0.08
    reach_scale: float = 10.0
    push_down_scale: float = 50.0
    drop_penalty: float = 2.0
    grasp_bonus: float = 0.25
    lift_progress_scale: float = 2.0
    binary_lift_bonus: float = 1.0
    target_bonus: float = 1.0
    action_rate_scale: float = 0.01
    success_bonus: float = 10.0


@dataclass(frozen=True)
class LiftState:
    gripper_to_cube_m: float
    cube_height_m: float
    is_grasping: bool
    was_grasping: bool = False
    is_success: bool = False
    action: FloatArray | None = None
    previous_action: FloatArray | None = None


@dataclass(frozen=True)
class LiftReward:
    total: float
    reach: float
    push_down: float
    drop: float
    grasp: float
    lift_progress: float
    binary_lift: float
    target: float
    action_rate: float
    success: float


def compute_lift_reward(
    state: LiftState,
    config: LiftRewardConfig = LiftRewardConfig(),
) -> LiftReward:
    """Compute dense reward and expose every component for telemetry.

    The action-rate penalty begins only near the target.  Applying it during
    early exploration can reward the policy for remaining motionless.
    """
    lift_range = config.target_height_m - config.cube_rest_height_m
    if lift_range <= 0:
        raise ValueError("target height must exceed cube rest height")

    reach = float(1.0 - np.tanh(config.reach_scale * state.gripper_to_cube_m))
    push_down = 0.0
    if state.cube_height_m < config.push_down_threshold_m:
        push_down = -(
            config.push_down_threshold_m - state.cube_height_m
        ) * config.push_down_scale
    drop = -config.drop_penalty if state.was_grasping and not state.is_grasping else 0.0
    grasp = config.grasp_bonus if state.is_grasping else 0.0

    lift_progress = 0.0
    if state.is_grasping:
        progress = max(0.0, state.cube_height_m - config.cube_rest_height_m) / lift_range
        lift_progress = progress * config.lift_progress_scale

    binary_lift = (
        config.binary_lift_bonus
        if state.cube_height_m > config.binary_lift_height_m
        else 0.0
    )
    target = config.target_bonus if state.cube_height_m > config.target_height_m else 0.0

    action_rate = 0.0
    if (
        state.action is not None
        and state.previous_action is not None
        and state.cube_height_m > config.smoothing_start_height_m
    ):
        action = np.asarray(state.action, dtype=np.float64)
        previous = np.asarray(state.previous_action, dtype=np.float64)
        if action.shape != previous.shape:
            raise ValueError("action and previous_action must have the same shape")
        action_rate = -config.action_rate_scale * float(np.sum((action - previous) ** 2))

    success = config.success_bonus if state.is_success else 0.0
    components = (
        reach,
        push_down,
        drop,
        grasp,
        lift_progress,
        binary_lift,
        target,
        action_rate,
        success,
    )
    return LiftReward(float(sum(components)), *components)
