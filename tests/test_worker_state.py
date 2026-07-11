from samurai_controller.worker_state import WorkerSnapshot, latest_snapshot
from samurai_controller.motion_logic import PoseMetrics


def test_latest_snapshot_returns_none_for_empty_queue():
    assert latest_snapshot([]) is None


def test_latest_snapshot_returns_newest_item():
    first = WorkerSnapshot(metrics=PoseMetrics(right_swing_speed=0.1), logs=["first"], fps=10.0)
    second = WorkerSnapshot(metrics=PoseMetrics(right_swing_speed=0.9), logs=["second"], fps=20.0)

    assert latest_snapshot([first, second]) == second
