"""Stable failure labels used by training, evaluation, and curriculum selection."""

from dataclasses import dataclass
from enum import StrEnum


class FailureReason(StrEnum):
    SUCCESS = "success"
    TIMEOUT = "timeout"
    COLLISION = "collision"
    DROPPED_OBJECT = "dropped_object"
    MISSED_TARGET = "missed_target"
    BAD_ORIENTATION = "bad_orientation"
    EXCESS_FORCE = "excess_force"
    JOINT_LIMIT = "joint_limit"
    UNSTABLE_MOTION = "unstable_motion"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class EpisodeOutcome:
    success: bool
    timed_out: bool = False
    dropped_object: bool = False
    excess_force: bool = False
    joint_limit: bool = False
    unstable_motion: bool = False
    collision: bool = False
    position_ok: bool = False
    orientation_ok: bool = False


def classify_failure(outcome: EpisodeOutcome) -> FailureReason:
    """Return exactly one deterministic terminal category for aggregate reporting."""
    if outcome.success:
        return FailureReason.SUCCESS
    if outcome.dropped_object:
        return FailureReason.DROPPED_OBJECT
    if outcome.excess_force:
        return FailureReason.EXCESS_FORCE
    if outcome.joint_limit:
        return FailureReason.JOINT_LIMIT
    if outcome.unstable_motion:
        return FailureReason.UNSTABLE_MOTION
    if outcome.collision:
        return FailureReason.COLLISION
    if outcome.position_ok and not outcome.orientation_ok:
        return FailureReason.BAD_ORIENTATION
    if not outcome.position_ok:
        return FailureReason.MISSED_TARGET
    if outcome.timed_out:
        return FailureReason.TIMEOUT
    return FailureReason.UNKNOWN
