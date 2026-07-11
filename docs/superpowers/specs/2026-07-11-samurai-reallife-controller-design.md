# Samurai Real-Life Controller Design

## Goal

Build a Windows Python app that lets a player control Roblox samurai combat actions with webcam body gestures while keeping normal keyboard/mouse control for movement and camera.

## Scope

The first version targets Roblox samurai games with these binds:

| Game action | Input |
| --- | --- |
| Light Attack | M1 |
| Heavy Attack | M2 |
| Parry / Block | F tap / F hold |
| Dodge | Q |
| Lock to Enemy | T |
| Mouse Lock toggle | Ctrl |
| Jump | Space |
| Ultimate | R |

Movement (`WASD`) and camera aiming stay manual for playability.

## Architecture

The app has a pure motion-decision core and optional runtime adapters. Tests cover the core without requiring a webcam, Roblox, MediaPipe, or Windows input APIs.

- `samurai_controller.motion_logic`: turns normalized pose metrics into action events.
- `samurai_controller.input_sender`: sends taps, holds, mouse clicks, and dry-run logs.
- `samurai_controller.pose_detector`: uses MediaPipe Pose when installed and converts landmarks to pose metrics.
- `samurai_controller.app`: OpenCV preview loop with DRY-RUN/LIVE toggle and hotkeys.
- `samurai_controller.winfocus`: checks whether the selected Roblox window is focused before sending input.

## Gesture Design

- Right-hand fast swing: M1 light attack.
- Right-hand large extension: M2 heavy attack.
- Both wrists near face and close together:
  - brief guard pulse: tap F for parry.
  - held guard: hold F for block.
- Quick body drop: tap Q for dodge.
- Left hand extended forward/side: tap T to lock enemy.
- Head/torso jump upward: tap Space.
- Both wrists above head: tap R ultimate.
- Crossed hands near chest: tap Ctrl mouse lock toggle.

Each action uses cooldowns and re-arm thresholds to prevent repeated unwanted inputs.

## Safety

The default mode is DRY-RUN. LIVE mode only sends inputs when the target window contains `Roblox` or no target filtering is selected. This app only sends normal keyboard and mouse inputs; it does not inspect Roblox memory, modify game files, or bypass anti-cheat systems.

## Testing

Unit tests cover action mapping, cooldowns, holds, dry-run logging, and focus gating. Runtime webcam behavior is manually verified by running the app in DRY-RUN first.
