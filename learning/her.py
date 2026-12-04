"""Small reference implementation of future-goal HER relabelling.

This module validates task semantics locally. A production Isaac Lab integration should apply the same
rules inside the selected off-policy replay buffer without moving GPU rollouts back to Python lists.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
RewardFunction = Callable[[FloatArray, FloatArray], float]
SuccessFunction = Callable[[FloatArray, FloatArray], bool]


@dataclass(frozen=True)
class GoalTransition:
    observation: FloatArray
    achieved_goal: FloatArray
    desired_goal: FloatArray
    action: FloatArray
    next_observation: FloatArray
    next_achieved_goal: FloatArray
    reward: float
    terminated: bool
    truncated: bool = False


def relabel_future_goals(
    episode: Sequence[GoalTransition],
    compute_reward: RewardFunction,
    is_success: SuccessFunction,
    *,
    sampled_goals_per_transition: int = 4,
    rng: np.random.Generator | None = None,
) -> list[GoalTransition]:
    """Return relabelled copies while leaving every original transition untouched.

    For transition ``i``, goals are sampled from achieved states at or after its next state. Reward and
    task termination are recomputed against the new goal. Time-limit truncation remains independent.
    """
    if sampled_goals_per_transition < 1:
        raise ValueError("sampled_goals_per_transition must be positive")
    if not episode:
        return []
    generator = rng or np.random.default_rng()
    relabelled = []
    for index, transition in enumerate(episode):
        future_indices = generator.integers(index, len(episode), size=sampled_goals_per_transition)
        for future_index in future_indices:
            desired_goal = np.array(episode[int(future_index)].next_achieved_goal, copy=True)
            reward = float(compute_reward(transition.next_achieved_goal, desired_goal))
            relabelled.append(
                replace(
                    transition,
                    desired_goal=desired_goal,
                    reward=reward,
                    terminated=bool(is_success(transition.next_achieved_goal, desired_goal)),
                )
            )
    return relabelled
