from __future__ import annotations

from dataclasses import dataclass, field

from samurai_controller.motion_logic import PoseMetrics


@dataclass(frozen=True)
class WorkerSnapshot:
    metrics: PoseMetrics
    logs: list[str] = field(default_factory=list)
    fps: float = 0.0
    frame_rgb: object | None = None


def latest_snapshot(items: list[WorkerSnapshot]) -> WorkerSnapshot | None:
    if not items:
        return None
    return items[-1]
