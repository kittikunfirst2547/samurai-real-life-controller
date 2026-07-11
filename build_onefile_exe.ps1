python -m PyInstaller `
  --noconfirm `
  --clean `
  --name SamuraiController-OneFile `
  --windowed `
  --onefile `
  --collect-all customtkinter `
  --collect-data mediapipe `
  --collect-binaries mediapipe `
  --hidden-import PIL._tkinter_finder `
  --exclude-module jax `
  --exclude-module jaxlib `
  --exclude-module scipy `
  --exclude-module matplotlib `
  --exclude-module pytest `
  --exclude-module cryptography `
  samurai_controller/gui.py
