from __future__ import annotations


def target_focused(target_substring: str = "Roblox") -> bool:
    if not target_substring:
        return True
    try:
        import win32gui
    except ImportError:
        return False

    hwnd = win32gui.GetForegroundWindow()
    title = win32gui.GetWindowText(hwnd)
    return target_substring.lower() in title.lower()
