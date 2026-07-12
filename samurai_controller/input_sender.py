from __future__ import annotations

import time
from collections.abc import Callable, Iterable

from samurai_controller.motion_logic import ActionEvent


class PyDirectInputDriver:
    def __init__(self) -> None:
        try:
            import pydirectinput
        except ImportError as exc:
            raise RuntimeError(
                "pydirectinput is required for LIVE mode. Install requirements.txt first."
            ) from exc
        self._pydirectinput = pydirectinput

    def tap(self, input_name: str) -> None:
        if input_name == "m1":
            self._pydirectinput.click(button="left")
        elif input_name == "m2":
            self._pydirectinput.click(button="right")
        else:
            self._pydirectinput.press(input_name)

    def hold(self, input_name: str) -> None:
        self._pydirectinput.keyDown(input_name)

    def release(self, input_name: str) -> None:
        self._pydirectinput.keyUp(input_name)


class InputSender:
    def __init__(
        self,
        *,
        driver=None,
        dry_run: bool = True,
        focus_checker: Callable[[], bool] | None = None,
        sleeper: Callable[[float], None] = time.sleep,
        hold_tap_seconds: float = 0.08,
    ) -> None:
        self.driver = driver
        self.dry_run = dry_run
        self.focus_checker = focus_checker if focus_checker is not None else (lambda: True)
        self.sleeper = sleeper
        self.hold_tap_seconds = hold_tap_seconds

    def toggle_dry_run(self) -> bool:
        self.dry_run = not self.dry_run
        return self.dry_run

    def send_events(self, events: Iterable[ActionEvent]) -> list[str]:
        logs: list[str] = []
        for event in events:
            if self.dry_run:
                logs.append(f"DRY {event.kind} {event.input_name}")
                continue
            if not self.focus_checker():
                logs.append(f"BLOCKED {event.kind} {event.input_name}")
                continue
            self._send(event)
            logs.append(f"SENT {event.kind} {event.input_name}")
        return logs

    def _send(self, event: ActionEvent) -> None:
        if self.driver is None:
            self.driver = PyDirectInputDriver()
        if event.kind == "tap":
            self.driver.tap(event.input_name)
        elif event.kind == "hold":
            self.driver.hold(event.input_name)
        elif event.kind == "hold_tap":
            self.driver.hold(event.input_name)
            self.sleeper(self.hold_tap_seconds)
            self.driver.release(event.input_name)
        elif event.kind == "release":
            self.driver.release(event.input_name)
        else:
            raise ValueError(f"Unknown action event kind: {event.kind}")
