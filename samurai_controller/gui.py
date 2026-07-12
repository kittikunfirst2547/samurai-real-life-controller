from __future__ import annotations

import sys
import threading
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from queue import SimpleQueue

from samurai_controller import config
from samurai_controller.app import check_runtime
from samurai_controller.camera_utils import open_first_camera
from samurai_controller.frame_utils import mirror_display_frame
from samurai_controller.gui_state import focus_label, meter_rows, mode_label, trim_logs
from samurai_controller.input_sender import InputSender
from samurai_controller.motion_logic import MotionLogic, PoseMetrics
from samurai_controller.pose_detector import PoseDetector
from samurai_controller.worker_state import WorkerSnapshot
from samurai_controller.winfocus import target_focused


@dataclass
class RuntimeState:
    running: bool = False
    fps: float = 0.0
    metrics: PoseMetrics = PoseMetrics()


class SamuraiControllerGUI:
    def __init__(self) -> None:
        self.ctk = _import_customtkinter()
        self.cv2 = _import_cv2()
        self.Image = _import_pil_image()
        self.ImageTk = _import_pil_imagetk()

        self.ctk.set_appearance_mode("dark")
        self.ctk.set_default_color_theme("blue")

        self.root = self.ctk.CTk()
        self.root.title("Samurai Real-Life Controller")
        self.root.geometry("1180x720")
        self.root.minsize(1040, 640)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.state = RuntimeState()
        self.logic = MotionLogic()
        self.sender = InputSender(
            dry_run=config.DRY_RUN_START,
            focus_checker=lambda: target_focused(config.TARGET_WINDOW),
        )
        self.worker_thread: threading.Thread | None = None
        self.worker_stop: threading.Event | None = None
        self.snapshots: SimpleQueue[WorkerSnapshot] = SimpleQueue()
        self.logs: list[str] = ["Ready. Start in DRY-RUN."]
        self.preview_image = None
        self.meter_bars: dict[str, object] = {}

        self._build_layout()
        self._refresh_status()
        self._schedule_status_refresh()

    def run(self) -> None:
        self.root.mainloop()

    def _build_layout(self) -> None:
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=0)
        self.root.grid_rowconfigure(0, weight=1)

        self.preview = self.ctk.CTkLabel(self.root, text="Camera preview", anchor="center")
        self.preview.grid(row=0, column=0, sticky="nsew", padx=(16, 8), pady=16)

        panel = self.ctk.CTkFrame(self.root, width=330)
        panel.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=16)
        panel.grid_columnconfigure(0, weight=1)

        title = self.ctk.CTkLabel(panel, text="Samurai Controller", font=self.ctk.CTkFont(size=22, weight="bold"))
        title.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))

        self.mode_label = self.ctk.CTkLabel(panel, text="", font=self.ctk.CTkFont(size=18, weight="bold"))
        self.mode_label.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 4))

        self.focus_label = self.ctk.CTkLabel(panel, text="")
        self.focus_label.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))

        self.start_button = self.ctk.CTkButton(panel, text="Start Camera", command=self.start_camera)
        self.start_button.grid(row=3, column=0, sticky="ew", padx=16, pady=4)

        self.stop_button = self.ctk.CTkButton(panel, text="Stop", command=self.stop_camera, state="disabled")
        self.stop_button.grid(row=4, column=0, sticky="ew", padx=16, pady=4)

        self.live_switch = self.ctk.CTkSwitch(panel, text="LIVE mode", command=self.toggle_live)
        self.live_switch.grid(row=5, column=0, sticky="w", padx=16, pady=(12, 4))

        self.reset_button = self.ctk.CTkButton(panel, text="Reset Logic", command=self.reset_logic)
        self.reset_button.grid(row=6, column=0, sticky="ew", padx=16, pady=4)

        self.check_button = self.ctk.CTkButton(panel, text="Check Runtime", command=self.check_runtime)
        self.check_button.grid(row=7, column=0, sticky="ew", padx=16, pady=(4, 14))

        self.status_label = self.ctk.CTkLabel(panel, text="FPS: 0.0")
        self.status_label.grid(row=8, column=0, sticky="ew", padx=16, pady=(0, 8))

        meters_label = self.ctk.CTkLabel(panel, text="Gesture Meters", font=self.ctk.CTkFont(size=15, weight="bold"))
        meters_label.grid(row=9, column=0, sticky="w", padx=16, pady=(8, 4))

        row = 10
        for name, _ in meter_rows(PoseMetrics()):
            label = self.ctk.CTkLabel(panel, text=name, anchor="w")
            label.grid(row=row, column=0, sticky="ew", padx=16, pady=(2, 0))
            bar = self.ctk.CTkProgressBar(panel)
            bar.set(0)
            bar.grid(row=row + 1, column=0, sticky="ew", padx=16, pady=(0, 2))
            self.meter_bars[name] = bar
            row += 2

        log_label = self.ctk.CTkLabel(panel, text="Action Log", font=self.ctk.CTkFont(size=15, weight="bold"))
        log_label.grid(row=row, column=0, sticky="w", padx=16, pady=(12, 4))
        self.log_box = self.ctk.CTkTextbox(panel, height=120)
        self.log_box.grid(row=row + 1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        panel.grid_rowconfigure(row + 1, weight=1)

    def start_camera(self) -> None:
        if self.state.running:
            return
        self.state.running = True
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self._append_log("Starting camera...")
        self.worker_stop = threading.Event()
        self.worker_thread = threading.Thread(
            target=self._camera_worker,
            args=(self.worker_stop,),
            daemon=True,
        )
        self.worker_thread.start()
        self.root.after(50, self._poll_worker)

    def stop_camera(self) -> None:
        self.state.running = False
        if self.worker_stop is not None:
            self.worker_stop.set()
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.preview.configure(text="Camera stopped", image=None)

    def toggle_live(self) -> None:
        self.sender.dry_run = self.live_switch.get() == 0
        self._append_log(f"Mode changed to {mode_label(self.sender.dry_run)}")
        self._refresh_status()

    def reset_logic(self) -> None:
        self.logic = MotionLogic()
        self._append_log("Logic reset")

    def check_runtime(self) -> None:
        messages: list[str] = []
        ok = check_runtime(write=messages.append)
        for message in messages:
            self._append_log(message)
        self._append_log("Runtime check passed" if ok else "Runtime check failed")

    def close(self) -> None:
        self.stop_camera()
        self.root.destroy()

    def _camera_worker(self, stop_event: threading.Event) -> None:
        capture = None
        last_frame_at = time.monotonic()
        fps = 0.0
        try:
            detector = PoseDetector()
            capture, camera_index = open_first_camera(
                self.cv2,
                candidate_indices=config.CAMERA_CANDIDATE_INDICES,
                width=config.CAMERA_WIDTH,
                height=config.CAMERA_HEIGHT,
            )
            self.snapshots.put(WorkerSnapshot(metrics=PoseMetrics(), logs=[f"Camera started: index {camera_index}"], fps=0.0))
            while not stop_event.is_set():
                ok, frame = capture.read()
                if not ok:
                    self.snapshots.put(WorkerSnapshot(metrics=PoseMetrics(), logs=["Camera frame read failed"], fps=fps))
                    break

                metrics = detector.detect(frame) or PoseMetrics()
                now = time.monotonic()
                dt = max(0.0001, now - last_frame_at)
                fps = (fps * 0.85) + ((1.0 / dt) * 0.15)
                last_frame_at = now

                logs: list[str] = []
                events = self.logic.update(metrics, now=now)
                try:
                    logs = self.sender.send_events(events)
                except RuntimeError as exc:
                    self.sender.dry_run = True
                    logs = [str(exc), "Switched back to DRY-RUN"]

                preview_frame = mirror_display_frame(self.cv2, frame, enabled=config.MIRROR_CAMERA_PREVIEW)
                frame_rgb = self.cv2.cvtColor(preview_frame, self.cv2.COLOR_BGR2RGB)
                self.snapshots.put(WorkerSnapshot(metrics=metrics, logs=logs, fps=fps, frame_rgb=frame_rgb))
                time.sleep(0.01)
        except Exception as exc:
            self.snapshots.put(WorkerSnapshot(metrics=PoseMetrics(), logs=[str(exc)], fps=fps))
        finally:
            if capture is not None:
                capture.release()
            self.snapshots.put(WorkerSnapshot(metrics=PoseMetrics(), logs=["Camera stopped"], fps=fps))

    def _poll_worker(self) -> None:
        latest: WorkerSnapshot | None = None
        while not self.snapshots.empty():
            latest = self.snapshots.get()
        if latest is not None:
            self.state.metrics = latest.metrics
            self.state.fps = latest.fps
            for log in latest.logs:
                self._append_log(log)
            if latest.frame_rgb is not None:
                self._update_preview(latest.frame_rgb)
            if any(log == "Switched back to DRY-RUN" for log in latest.logs):
                self.live_switch.deselect()

        if self.worker_thread is not None and not self.worker_thread.is_alive() and self.state.running:
            self.state.running = False
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")

        if self.state.running:
            self.root.after(33, self._poll_worker)

    def _update_preview(self, frame_rgb) -> None:
        width = max(320, self.preview.winfo_width())
        height = max(240, self.preview.winfo_height())
        frame = self.cv2.resize(frame_rgb, (width, height))
        image = self.Image.fromarray(frame)
        self.preview_image = self.ImageTk.PhotoImage(image)
        self.preview.configure(image=self.preview_image, text="")

    def _refresh_status(self) -> None:
        focused = target_focused(config.TARGET_WINDOW)
        self.mode_label.configure(text=mode_label(self.sender.dry_run))
        self.focus_label.configure(text=focus_label(focused))
        self.status_label.configure(text=f"FPS: {self.state.fps:4.1f}")
        for name, value in meter_rows(self.state.metrics):
            self.meter_bars[name].set(max(0.0, min(1.0, value)))
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("end", "\n".join(self.logs[-8:]))
        self.log_box.configure(state="disabled")

    def _schedule_status_refresh(self) -> None:
        self._refresh_status()
        self.root.after(500, self._schedule_status_refresh)

    def _append_log(self, message: str) -> None:
        self.logs = trim_logs([*self.logs, message], 8)


def _import_customtkinter():
    try:
        import customtkinter
    except ImportError as exc:
        raise RuntimeError("customtkinter is required. Run: python -m pip install -r requirements.txt") from exc
    return customtkinter


def _import_cv2():
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("opencv-python is required. Run: python -m pip install -r requirements.txt") from exc
    return cv2


def _import_pil_image():
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required. Run: python -m pip install -r requirements.txt") from exc
    return Image


def _import_pil_imagetk():
    try:
        from PIL import ImageTk
    except ImportError as exc:
        raise RuntimeError("Pillow ImageTk is required. Run: python -m pip install -r requirements.txt") from exc
    return ImageTk


def check_gui_runtime(
    *,
    base_check: Callable[[Callable[[str], None]], bool] | None = None,
    importers: Iterable[Callable[[], object]] | None = None,
    write: Callable[[str], None] = print,
) -> bool:
    if base_check is None:
        base_check = lambda output: check_runtime(write=output)
    if importers is None:
        importers = (_import_customtkinter, _import_pil_image, _import_pil_imagetk, _import_cv2)

    for importer in importers:
        try:
            importer()
        except Exception as exc:
            write(f"GUI dependency: {exc}")
            return False
        write("GUI dependency: ok")
    return base_check(write)


def main() -> int:
    if "--check" in sys.argv:
        return 0 if check_gui_runtime() else 1
    try:
        SamuraiControllerGUI().run()
    except RuntimeError as exc:
        print(exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
