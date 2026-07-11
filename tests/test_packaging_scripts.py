from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_script(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_onefile_build_collects_camera_runtime_like_debug_build():
    script = read_script("build_onefile_exe.ps1")

    assert "--collect-all mediapipe" in script
    assert "--collect-all cv2" in script
    assert "--hidden-import matplotlib.pyplot" in script


def test_onefile_build_does_not_exclude_runtime_dependencies():
    script = read_script("build_onefile_exe.ps1")

    assert "--exclude-module matplotlib" not in script
    assert "--exclude-module scipy" not in script
    assert "--exclude-module cryptography" not in script
