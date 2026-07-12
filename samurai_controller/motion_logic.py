from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PoseMetrics:
    right_swing_speed: float = 0.0
    left_swing_speed: float = 0.0
    right_extension: float = 0.0
    guard_score: float = 0.0
    body_drop: float = 0.0
    left_extension: float = 0.0
    jump_rise: float = 0.0
    ultimate_score: float = 0.0
    mouse_lock_score: float = 0.0


@dataclass(frozen=True)
class ActionEvent:
    kind: str
    input_name: str


class MotionLogic:
    def __init__(
        self,
        *,
        action_cooldown_seconds: float = 0.45,
        block_hold_seconds: float = 0.35,
        swing_threshold: float = 0.75,
        heavy_threshold: float = 0.85,
        guard_threshold: float = 0.7,
        dodge_threshold: float = 0.45,
        lock_threshold: float = 0.75,
        jump_threshold: float = 0.45,
        ultimate_threshold: float = 0.85,
        mouse_lock_threshold: float = 0.8,
    ) -> None:
        self.action_cooldown_seconds = action_cooldown_seconds
        self.block_hold_seconds = block_hold_seconds
        self.swing_threshold = swing_threshold
        self.heavy_threshold = heavy_threshold
        self.guard_threshold = guard_threshold
        self.dodge_threshold = dodge_threshold
        self.lock_threshold = lock_threshold
        self.jump_threshold = jump_threshold
        self.ultimate_threshold = ultimate_threshold
        self.mouse_lock_threshold = mouse_lock_threshold

        self._last_action_at: dict[str, float] = {}
        self._armed = {
            "m1": True,
            "m2": True,
            "q": True,
            "t": True,
            "space": True,
            "r": True,
            "ctrl": True,
        }
        self._guard_started_at: float | None = None
        self._blocking = False

    def update(self, metrics: PoseMetrics, now: float) -> list[ActionEvent]:
        events: list[ActionEvent] = []
        events.extend(self._update_guard(metrics, now))

        if metrics.ultimate_score >= self.ultimate_threshold:
            events.extend(self._tap_once("r", now))
        else:
            self._armed["r"] = True

        heavy_triggered = metrics.right_swing_speed >= self.heavy_threshold
        if heavy_triggered:
            events.extend(self._tap_once("m2", now))
        else:
            self._armed["m2"] = True

        if not heavy_triggered and metrics.left_swing_speed >= self.swing_threshold:
            events.extend(self._tap_once("m1", now))
        else:
            self._armed["m1"] = True

        if metrics.body_drop >= self.dodge_threshold:
            events.extend(self._tap_once("q", now))
        else:
            self._armed["q"] = True

        if metrics.left_extension >= self.lock_threshold:
            events.extend(self._tap_once("t", now))
        else:
            self._armed["t"] = True

        if metrics.jump_rise >= self.jump_threshold:
            events.extend(self._tap_once("space", now, kind="hold_tap"))
        else:
            self._armed["space"] = True

        if metrics.mouse_lock_score >= self.mouse_lock_threshold:
            events.extend(self._tap_once("ctrl", now))
        else:
            self._armed["ctrl"] = True

        return events

    def _update_guard(self, metrics: PoseMetrics, now: float) -> list[ActionEvent]:
        guard_active = metrics.guard_score >= self.guard_threshold
        if guard_active:
            if self._guard_started_at is None:
                self._guard_started_at = now
            if not self._blocking and now - self._guard_started_at >= self.block_hold_seconds:
                self._blocking = True
                return [ActionEvent("hold", "f")]
            return []

        if self._guard_started_at is None:
            return []

        held_for = now - self._guard_started_at
        self._guard_started_at = None
        if self._blocking:
            self._blocking = False
            return [ActionEvent("release", "f")]
        if held_for < self.block_hold_seconds:
            return [ActionEvent("tap", "f")]
        return []

    def _tap_once(self, input_name: str, now: float, *, kind: str = "tap") -> list[ActionEvent]:
        if not self._armed[input_name]:
            return []
        last_at = self._last_action_at.get(input_name, -1_000_000.0)
        if now - last_at < self.action_cooldown_seconds:
            return []
        self._armed[input_name] = False
        self._last_action_at[input_name] = now
        return [ActionEvent(kind, input_name)]
