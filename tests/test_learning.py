import numpy as np

from learning.failures import EpisodeOutcome, FailureReason, classify_failure
from learning.her import GoalTransition, relabel_future_goals


def transition(position: float, next_position: float, goal: float) -> GoalTransition:
    return GoalTransition(
        observation=np.array([position]),
        achieved_goal=np.array([position]),
        desired_goal=np.array([goal]),
        action=np.array([next_position - position]),
        next_observation=np.array([next_position]),
        next_achieved_goal=np.array([next_position]),
        reward=-1.0,
        terminated=False,
    )


def reward(achieved: np.ndarray, desired: np.ndarray) -> float:
    return 0.0 if success(achieved, desired) else -1.0


def success(achieved: np.ndarray, desired: np.ndarray) -> bool:
    return bool(np.linalg.norm(achieved - desired) < 1e-9)


def test_her_relabels_copies_without_changing_original_episode():
    episode = [transition(0, 1, 10), transition(1, 2, 10), transition(2, 3, 10)]
    relabelled = relabel_future_goals(
        episode,
        reward,
        success,
        sampled_goals_per_transition=3,
        rng=np.random.default_rng(7),
    )

    assert len(relabelled) == 9
    assert all(item.desired_goal[0] >= item.next_achieved_goal[0] for item in relabelled)
    assert any(item.reward == 0 and item.terminated for item in relabelled)
    assert all(item.desired_goal[0] == 10 for item in episode)
    assert all(item.reward == -1 and not item.terminated for item in episode)


def test_failure_classifier_uses_safety_first_precedence():
    assert classify_failure(EpisodeOutcome(success=True)) is FailureReason.SUCCESS
    assert (
        classify_failure(EpisodeOutcome(success=False, timed_out=True, dropped_object=True))
        is FailureReason.DROPPED_OBJECT
    )
    assert (
        classify_failure(EpisodeOutcome(success=False, position_ok=True, orientation_ok=False))
        is FailureReason.BAD_ORIENTATION
    )
    assert classify_failure(EpisodeOutcome(success=False, timed_out=True)) is FailureReason.MISSED_TARGET
