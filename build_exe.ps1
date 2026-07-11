python -m PyInstaller `
  --noconfirm `
  --clean `
  --name SamuraiController `
  --windowed `
  --collect-all customtkinter `
  --collect-all mediapipe `
  --collect-all cv2 `
  --hidden-import PIL._tkinter_finder `
  samurai_controller/gui.py
