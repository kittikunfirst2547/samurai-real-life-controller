from __future__ import annotations

from collections.abc import Iterable


class CameraOpenError(RuntimeError):
    pass


def open_first_camera(
    cv2,
    *,
    candidate_indices: Iterable[int],
    width: int,
    height: int,
):
    tried: list[int] = []
    for index in candidate_indices:
        tried.append(index)
        capture = cv2.VideoCapture(index)
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        if capture.isOpened():
            return capture, index
        capture.release()

    tried_text = ", ".join(str(index) for index in tried)
    raise CameraOpenError(
        "Could not open a camera. Tried indexes: "
        f"{tried_text}. Close Zoom/OBS/Discord/browser camera tabs, then check "
        "Windows Settings > Privacy & security > Camera and allow desktop apps."
    )
