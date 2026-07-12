from __future__ import annotations

from samurai_controller.motion_logic import PoseMetrics


def mode_label(dry_run: bool) -> str:
    return "DRY-RUN" if dry_run else "LIVE"


def focus_label(focused: bool) -> str:
    return "Roblox Focused" if focused else "Roblox Not Focused"


def trim_logs(logs: list[str], limit: int = 8) -> list[str]:
    if limit <= 0:
        return []
    return logs[-limit:]


def meter_rows(metrics: PoseMetrics) -> list[tuple[str, float]]:
    return [
        ("Light(L)", metrics.left_swing_speed),
        ("Heavy(R)", metrics.right_swing_speed),
        ("Guard", metrics.guard_score),
        ("Dodge", metrics.body_drop),
        ("Lock", metrics.left_extension),
        ("Jump", metrics.jump_rise),
        ("Ultimate", metrics.ultimate_score),
        ("MouseLock", metrics.mouse_lock_score),
    ]
