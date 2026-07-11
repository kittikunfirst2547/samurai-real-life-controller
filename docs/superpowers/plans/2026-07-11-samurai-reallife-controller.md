# Samurai Real-Life Controller Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a usable Windows Python webcam controller for Roblox samurai combat actions.

**Architecture:** Keep gesture detection decisions in a pure, tested core. Runtime adapters handle MediaPipe, OpenCV, focus detection, and input sending.

**Tech Stack:** Python 3.10+, pytest, OpenCV, MediaPipe, pydirectinput, pywin32 optional.

## Global Constraints

- Default runtime mode is DRY-RUN.
- Dodge key is `Q`.
- Movement (`WASD`) and camera control remain manual.
- The app must not modify Roblox or bypass anti-cheat systems.
- Pure logic must be testable without webcam or Windows-only dependencies.

---

### Task 1: Core motion logic

**Files:**
- Create: `samurai_controller/motion_logic.py`
- Create: `tests/test_motion_logic.py`

**Interfaces:**
- Produces: `PoseMetrics`, `ActionEvent`, `MotionLogic.update(metrics, now) -> list[ActionEvent]`

- [ ] Write failing tests for light, heavy, guard hold, parry tap, dodge, lock, jump, ultimate, mouse-lock toggle, and cooldown behavior.
- [ ] Run `python -m pytest tests/test_motion_logic.py -v` and verify failures.
- [ ] Implement minimal motion logic.
- [ ] Run tests and verify pass.

### Task 2: Input sender and focus gate

**Files:**
- Create: `samurai_controller/input_sender.py`
- Create: `samurai_controller/winfocus.py`
- Create: `tests/test_input_sender.py`

**Interfaces:**
- Consumes: `ActionEvent`
- Produces: `InputSender.send_events(events) -> list[str]`

- [ ] Write failing tests for dry-run logs, focus gating, tap, hold, release, and mouse events.
- [ ] Run `python -m pytest tests/test_input_sender.py -v` and verify failures.
- [ ] Implement minimal sender with optional `pydirectinput`.
- [ ] Run tests and verify pass.

### Task 3: Runtime app and pose adapter

**Files:**
- Create: `samurai_controller/pose_detector.py`
- Create: `samurai_controller/app.py`
- Create: `samurai_controller/config.py`
- Create: `requirements.txt`
- Create: `README.md`

**Interfaces:**
- Consumes: `MotionLogic`, `InputSender`
- Produces: runnable command `python -m samurai_controller.app`

- [ ] Implement MediaPipe/OpenCV runtime adapter.
- [ ] Add hotkeys: `T` toggles DRY-RUN/LIVE, `R` resets calibration, `Esc` exits.
- [ ] Add README usage and key mapping.
- [ ] Run `python -m compileall samurai_controller tests`.
- [ ] Run full `python -m pytest -v`.

## Self Review

The plan covers the spec requirements: samurai key mapping, DRY-RUN default, focus safety, pure tests, and a runnable webcam app. No placeholders remain.
