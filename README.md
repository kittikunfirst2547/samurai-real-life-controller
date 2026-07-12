# Samurai Real-Life Controller

Control Roblox samurai combat actions with webcam gestures while keeping normal `WASD` movement and mouse camera control.

## Gesture Mapping

| Gesture | Input |
| --- | --- |
| Fast left-hand swing | `M1` Light Attack |
| Fast right-hand swing | `M2` Heavy Attack |
| Short guard pulse | `F` Parry |
| Hold guard pose | Hold `F` Block |
| Crouch / duck like dodging a punch | `Q` Dodge |
| Extend left hand | `T` Lock to Enemy |
| Cross hands near chest | `Ctrl` Mouse Lock toggle |
| Real jump / clear upward body motion | `Space` Jump |
| Raise both hands above head | `R` Ultimate |

## Install

Requires Windows, Python 3.10+, a webcam, and Roblox.

```powershell
python -m pip install -r requirements.txt
python -m samurai_controller.gui --check
python -m samurai_controller.gui
```

## GUI Usage

1. Open Roblox and join your samurai game.
2. Run `python -m samurai_controller.gui`.
3. Click `Check Runtime`.
4. Click `Start Camera`.
5. Test gestures in `DRY-RUN` and watch the meters/logs.
6. Focus the Roblox window, then enable `LIVE mode`.

GUI controls:

- `Start Camera`: opens the webcam and starts gesture detection.
- `Stop`: releases the webcam.
- `LIVE mode`: sends keyboard/mouse input when Roblox is focused.
- `Reset Logic`: clears cooldowns and block state.
- `Check Runtime`: checks GUI, MediaPipe, and input dependencies.

## Camera Troubleshooting

When you click `Start Camera`, the app tries camera indexes `0, 1, 2, 3, 4` automatically.

If the camera still does not open:

- Close Zoom, OBS, Discord, browser camera tabs, and other apps using the webcam.
- Open Windows Settings > Privacy & security > Camera.
- Turn on camera access and allow desktop apps to access the camera.
- Try unplugging/replugging an external webcam.
- Restart the app after changing camera permissions.

## Built EXE

After building, run:

```powershell
.\dist\SamuraiController\SamuraiController.exe
```

Keep the `_internal` folder beside `SamuraiController.exe`. To move the app to another machine, use `dist\SamuraiController-win64.zip` and extract it first.

To rebuild the EXE:

```powershell
python -m pip install -r requirements-build.txt
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

## CLI Debug Mode

The original OpenCV debug window is still available:

```powershell
python -m samurai_controller.app --check
python -m samurai_controller.app
```

CLI hotkeys:

- `T`: toggle `DRY-RUN` / `LIVE`
- `R`: reset logic/cooldowns
- `Esc`: exit

## Safety

The app sends normal keyboard and mouse input only. It does not modify Roblox, read memory, or bypass anti-cheat systems. The default mode is always `DRY-RUN`.
