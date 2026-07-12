from samurai_controller.gui_state import focus_label, meter_rows, mode_label, trim_logs
from samurai_controller.motion_logic import PoseMetrics


def test_mode_label_shows_safe_or_live_mode():
    assert mode_label(True) == "DRY-RUN"
    assert mode_label(False) == "LIVE"


def test_focus_label_shows_roblox_focus_state():
    assert focus_label(True) == "Roblox Focused"
    assert focus_label(False) == "Roblox Not Focused"


def test_trim_logs_keeps_latest_entries():
    logs = ["a", "b", "c", "d"]

    assert trim_logs(logs, 2) == ["c", "d"]


def test_meter_rows_exposes_expected_metric_order():
    metrics = PoseMetrics(
        right_swing_speed=0.1,
        left_swing_speed=0.9,
        right_extension=0.2,
        guard_score=0.3,
        body_drop=0.4,
        left_extension=0.5,
        jump_rise=0.6,
        ultimate_score=0.7,
        mouse_lock_score=0.8,
    )

    assert meter_rows(metrics) == [
        ("Light(L)", 0.9),
        ("Heavy(R)", 0.1),
        ("Guard", 0.3),
        ("Dodge", 0.4),
        ("Lock", 0.5),
        ("Jump", 0.6),
        ("Ultimate", 0.7),
        ("MouseLock", 0.8),
    ]
