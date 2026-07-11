# Samurai Controller GUI Design

## Goal

Add an easy desktop GUI for the Samurai Real-Life Controller so the user can run the webcam controller without relying on OpenCV hotkeys or terminal output.

## Scope

The GUI is a Windows Python desktop window built with CustomTkinter. It keeps the existing CLI and pure motion/input modules intact.

The GUI provides:

- Start and Stop camera controls.
- DRY-RUN / LIVE switch.
- Runtime check button.
- Reset logic button.
- Roblox focus status.
- Camera preview.
- Live meters for Light, Heavy, Guard, Dodge, Lock, Jump, Ultimate, and MouseLock.
- Recent action log.

## Architecture

`samurai_controller.gui_state` contains testable state helpers for status labels, meter values, and log trimming. `samurai_controller.gui` owns CustomTkinter widgets, OpenCV capture, MediaPipe detection, input sending, and frame scheduling.

The GUI starts in DRY-RUN. LIVE mode still uses the existing `InputSender` focus gate, so input is only sent when the target Roblox window is focused.

## User Flow

1. Run `python -m samurai_controller.gui`.
2. Click `Check Runtime`.
3. Click `Start Camera`.
4. Test gestures in DRY-RUN and watch meters/logs.
5. Click the DRY-RUN / LIVE switch when Roblox is focused.
6. Click `Stop` or close the window.

## Testing

Unit tests cover GUI state helpers. Runtime verification covers imports, `--check`, compile, and the full existing test suite. Manual camera testing is still required on the user's machine because webcam/Roblox focus are external state.
