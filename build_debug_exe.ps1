python -m PyInstaller `
  --noconfirm `
  --clean `
  --name SamuraiController-Debug `
  --console `
  --onefile `
  --collect-all customtkinter `
  --collect-all mediapipe `
  --collect-all cv2 `
  --hidden-import PIL._tkinter_finder `
  --hidden-import matplotlib.pyplot `
  --exclude-module jax `
  --exclude-module jaxlib `
  samurai_controller/gui.py
