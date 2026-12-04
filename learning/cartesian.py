"""Simulator-independent Cartesian-control helpers for manipulation tasks.

The math and grasp sequence are adapted from ggand0/pick-101.  Keeping these
helpers independent of MuJoCo and Isaac makes the controller semantics testable
locally before wiring them to either simulator's Jacobian and articulation API.
"""

from dataclasses import dataclass
from enum import StrEnum

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def damped_least_squares(
    jacobian: FloatArray,
    error: FloatArray,
    *,
    damping: float = 0.1,
    max_delta: float | None = 0.5,
) -> FloatArray:
    """Solve ``dq = (J^T J + lambda^2 I)^-1 J^T error``.

    The damped solve remains well behaved close to singular configurations.
    ``jacobian`` may contain position rows only or stacked position/orientation
    rows.  The caller remains responsible for selecting active joints.
    """
    jacobian = np.asarray(jacobian, dtype=np.float64)
    error = np.asarray(error, dtype=np.float64)
    if jacobian.ndim != 2:
        raise ValueError("jacobian must be a matrix")
    if error.shape != (jacobian.shape[0],):
        raise ValueError("error size must match the number of Jacobian rows")
    if damping < 0:
        raise ValueError("damping cannot be negative")
    if max_delta is not None and max_delta <= 0:
        raise ValueError("max_delta must be positive")

    normal = jacobian.T @ jacobian
    regularizer = damping**2 * np.eye(jacobian.shape[1])
    right_hand_side = jacobian.T @ error
    try:
        delta = np.linalg.solve(normal + regularizer, right_hand_side)
    except np.linalg.LinAlgError:
        delta = np.linalg.pinv(jacobian) @ error

    if max_delta is not None:
        delta = np.clip(delta, -max_delta, max_delta)
    return delta


class GraspPhase(StrEnum):
    APPROACH = "approach"
    DESCEND = "descend"
    CLOSE = "close"
    LIFT = "lift"


@dataclass(frozen=True)
class TopDownGraspConfig:
    """Geometry for an SO-101 top-down grasp.

    ``finger_center_offset`` compensates for the SO-101's asymmetric fixed and
    moving fingers.  It must be calibrated against the selected robot asset.
    """

    approach_height_m: float = 0.03
    grasp_z_offset_m: float = 0.005
    finger_center_offset_m: tuple[float, float, float] = (0.0, -0.015, 0.0)
    lift_height_m: float = 0.08


@dataclass(frozen=True)
class GraspTarget:
    phase: GraspPhase
    position: FloatArray
    gripper_closed: bool


def top_down_grasp_targets(
    cube_position: FloatArray,
    config: TopDownGraspConfig = TopDownGraspConfig(),
) -> tuple[GraspTarget, ...]:
    """Build approach, descend, close and lift targets around a cube.

    These are task-space targets, not motor commands.  A simulator adapter must
    apply joint limits, collision checks and contact-based closing.
    """
    cube = np.asarray(cube_position, dtype=np.float64)
    if cube.shape != (3,):
        raise ValueError("cube_position must contain xyz")
    offset = np.asarray(config.finger_center_offset_m, dtype=np.float64)
    grasp = cube + offset + np.array([0.0, 0.0, config.grasp_z_offset_m])
    approach = grasp + np.array([0.0, 0.0, config.approach_height_m])
    lift = grasp.copy()
    lift[2] = max(lift[2], config.lift_height_m)
    return (
        GraspTarget(GraspPhase.APPROACH, approach, False),
        GraspTarget(GraspPhase.DESCEND, grasp, False),
        GraspTarget(GraspPhase.CLOSE, grasp.copy(), True),
        GraspTarget(GraspPhase.LIFT, lift, True),
    )
