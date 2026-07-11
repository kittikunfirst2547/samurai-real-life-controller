# Samurai Controller GUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a CustomTkinter GUI that makes the Samurai Real-Life Controller usable without terminal hotkeys.

**Architecture:** Keep existing motion/input modules unchanged where possible. Add a small tested `gui_state` module and a runtime `gui` module for widgets, camera loop, and controls.

**Tech Stack:** Python 3.10+, CustomTkinter, Pillow, OpenCV, MediaPipe, pytest.

## Global Constraints

- GUI starts in DRY-RUN.
- CLI command `python -m samurai_controller.app` must keep working.
- GUI command is `python -m samurai_controller.gui`.
- LIVE mode must keep Roblox focus gating.
- Unit tests must not require a webcam or real GUI display.

---

### Task 1: GUI State Helpers

**Files:**
- Create: `samurai_controller/gui_state.py`
- Create: `tests/test_gui_state.py`

**Interfaces:**
- Produces: `mode_label(dry_run: bool) -> str`, `focus_label(focused: bool) -> str`, `trim_logs(logs: list[str], limit: int) -> list[str]`, `meter_rows(metrics: PoseMetrics) -> list[tuple[str, float]]`

- [ ] Write failing tests for mode labels, focus labels, log trimming, and meter rows.
- [ ] Run `python -m pytest tests/test_gui_state.py -v` and verify failures.
- [ ] Implement helpers.
- [ ] Run `python -m pytest tests/test_gui_state.py -v` and verify pass.

### Task 2: CustomTkinter Runtime GUI

**Files:**
- Create: `samurai_controller/gui.py`
- Modify: `requirements.txt`

**Interfaces:**
- Consumes: `MotionLogic`, `InputSender`, `PoseDetector`, `gui_state`
- Produces: runnable command `python -m samurai_controller.gui`

- [ ] Add `customtkinter>=5.2` to requirements.
- [ ] Implement `SamuraiControllerGUI` with preview, controls, meters, focus status, and logs.
- [ ] Add `--check` support that reuses `check_runtime`.
- [ ] Keep camera loop scheduled with `after` so the window stays responsive.

### Task 3: Documentation and Verification

**Files:**
- Modify: `README.md`

**Interfaces:**
- Produces: user-facing GUI instructions.

- [ ] Document GUI install/run commands.
- [ ] Run `python -m pytest -v`.
- [ ] Run `python -m compileall samurai_controller tests`.
- [ ] Run `python -m samurai_controller.gui --check`.
- [ ] Commit the GUI work.

## Self Review

The plan covers all approved GUI requirements: Start/Stop, DRY/LIVE, runtime check, reset, focus status, preview, meters, logs, and safe LIVE mode. No placeholders remain.
