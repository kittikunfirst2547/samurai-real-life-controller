from __future__ import annotations

import time
from collections.abc import Callable

from samurai_controller import config
from samurai_controller.camera_utils import CameraOpenError, open_first_camera
from samurai_controller.frame_utils import mirror_display_frame
from samurai_controller.input_sender import InputSender
from samurai_controller.motion_logic import MotionLogic, PoseMetrics
from samurai_controller.pose_detector import PoseDetector
from samurai_controller.winfocus import target_focused


def main() -> int:
    import sys

    if "--check" in sys.argv:
        return 0 if check_runtime() else 1

    try:
        import cv2
    except ImportError:
        print("opencv-python is required. Run: python -m pip install -r requirements.txt")
        return 1

    try:
        detector = PoseDetector()
    except RuntimeError as exc:
        print(exc)
        print("Run: python -m pip install -r requirements.txt")
        return 1

    try:
        capture, camera_index = open_first_camera(
            cv2,
            candidate_indices=config.CAMERA_CANDIDATE_INDICES,
            width=config.CAMERA_WIDTH,
            height=config.CAMERA_HEIGHT,
        )
    except CameraOpenError as exc:
        print(exc)
        return 1

    logic = MotionLogic()
    sender = InputSender(
        dry_run=config.DRY_RUN_START,
        focus_checker=lambda: target_focused(config.TARGET_WINDOW),
    )

    last_logs: list[str] = []
    last_frame_time = time.monotonic()
    fps = 0.0
    print("Samurai Real-Life Controller")
    print(f"Camera started: index {camera_index}")
    print("Hotkeys: T toggle DRY/LIVE, R reset logic, Esc exit")

    while True:
        ok, frame = capture.read()
        if not ok:
            print("Camera frame read failed.")
            break

        metrics = detector.detect(frame)
        now = time.monotonic()
        dt = max(0.0001, now - last_frame_time)
        fps = (fps * 0.85) + ((1.0 / dt) * 0.15)
        last_frame_time = now

        if metrics is not None:
            events = logic.update(metrics, now=now)
            try:
                last_logs = sender.send_events(events) or last_logs[-4:]
            except RuntimeError as exc:
                sender.dry_run = True
                last_logs = [str(exc), "Switched back to DRY-RUN"]
        else:
            metrics = PoseMetrics()

        display_frame = mirror_display_frame(cv2, frame, enabled=config.MIRROR_CAMERA_PREVIEW)
        draw_overlay(display_frame, metrics, sender.dry_run, fps, last_logs)
        cv2.imshow("Samurai Real-Life Controller", display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        if key in (ord("t"), ord("T")):
            sender.toggle_dry_run()
        if key in (ord("r"), ord("R")):
            logic = MotionLogic()
            last_logs = ["RESET logic"]

    capture.release()
    cv2.destroyAllWindows()
    return 0


def check_runtime(
    *,
    pose_factory: Callable[[], object] = PoseDetector,
    driver_factory: Callable[[], object] | None = None,
    write: Callable[[str], None] = print,
) -> bool:
    if driver_factory is None:
        from samurai_controller.input_sender import PyDirectInputDriver

        driver_factory = PyDirectInputDriver

    try:
        pose_factory()
    except Exception as exc:
        write(f"Pose detector: {exc}")
        return False
    write("Pose detector: ok")

    try:
        driver_factory()
    except Exception as exc:
        write(f"Input driver: {exc}")
        return False
    write("Input driver: ok")
    return True


def draw_overlay(frame, metrics: PoseMetrics, dry_run: bool, fps: float, logs: list[str]) -> None:
    cv2 = __import__("cv2")
    mode = "DRY-RUN" if dry_run else "LIVE"
    color = (0, 220, 255) if dry_run else (0, 0, 255)
    lines = [
        f"MODE: {mode}  FPS: {fps:4.1f}",
        "T toggle live | R reset | Esc exit",
        f"Light(L) {metrics.left_swing_speed:.2f}  Heavy(R) {metrics.right_swing_speed:.2f}",
        f"Guard {metrics.guard_score:.2f}  Dodge {metrics.body_drop:.2f}",
        f"Lock {metrics.left_extension:.2f}  Jump {metrics.jump_rise:.2f}",
        f"Ultimate {metrics.ultimate_score:.2f}  MouseLock {metrics.mouse_lock_score:.2f}",
    ]
    y = 28
    for line in lines:
        cv2.putText(frame, line, (16, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, color, 2)
        y += 28
    for log in logs[-5:]:
        cv2.putText(frame, log, (16, y), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 255, 0), 2)
        y += 26


if __name__ == "__main__":
    raise SystemExit(main())
