from __future__ import annotations


def mirror_display_frame(cv2, frame, *, enabled: bool = True):
    if not enabled:
        return frame
    return cv2.flip(frame, 1)
