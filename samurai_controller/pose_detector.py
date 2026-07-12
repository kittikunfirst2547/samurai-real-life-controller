from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from samurai_controller.motion_logic import PoseMetrics


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float


def landmarks_to_metrics(
    landmarks: dict[str, Landmark],
    previous: dict[str, Landmark] | None,
) -> PoseMetrics:
    left_shoulder = landmarks["left_shoulder"]
    right_shoulder = landmarks["right_shoulder"]
    left_wrist = landmarks["left_wrist"]
    right_wrist = landmarks["right_wrist"]
    nose = landmarks["nose"]
    left_hip = landmarks["left_hip"]
    right_hip = landmarks["right_hip"]

    shoulder_width = max(0.05, distance(left_shoulder, right_shoulder))
    torso_y = (left_shoulder.y + right_shoulder.y + left_hip.y + right_hip.y) / 4
    shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
    hip_y = (left_hip.y + right_hip.y) / 2
    torso_len = max(0.05, hip_y - shoulder_y)

    right_swing_speed = 0.0
    left_swing_speed = 0.0
    motion_jump_rise = 0.0
    if previous and "right_wrist" in previous:
        right_swing_speed = distance(right_wrist, previous["right_wrist"]) / shoulder_width
    if previous and "left_wrist" in previous:
        left_swing_speed = distance(left_wrist, previous["left_wrist"]) / shoulder_width
    if previous and all(name in previous for name in ("left_shoulder", "right_shoulder", "left_hip", "right_hip")):
        previous_torso_y = (
            previous["left_shoulder"].y
            + previous["right_shoulder"].y
            + previous["left_hip"].y
            + previous["right_hip"].y
        ) / 4
        motion_jump_rise = max(0.0, (previous_torso_y - torso_y) / (torso_len * 0.45))

    right_extension = distance(right_wrist, right_shoulder) / shoulder_width
    left_extension = distance(left_wrist, left_shoulder) / shoulder_width

    wrist_gap = distance(left_wrist, right_wrist) / shoulder_width
    wrists_near_face = abs(((left_wrist.y + right_wrist.y) / 2) - nose.y) < torso_len * 0.45
    guard_score = 1.0 if wrists_near_face and wrist_gap < 0.55 else 0.0

    body_drop = max(0.0, (torso_y - 0.62) / 0.25)
    jump_rise = max(max(0.0, (0.50 - torso_y) / 0.20), motion_jump_rise)
    ultimate_score = 1.0 if left_wrist.y < nose.y - torso_len * 0.55 and right_wrist.y < nose.y - torso_len * 0.55 else 0.0
    mouse_lock_score = 1.0 if wrist_gap < 0.35 and left_wrist.y > nose.y + torso_len * 0.6 else 0.0

    return PoseMetrics(
        right_swing_speed=right_swing_speed,
        left_swing_speed=left_swing_speed,
        right_extension=right_extension,
        guard_score=guard_score,
        body_drop=body_drop,
        left_extension=left_extension,
        jump_rise=jump_rise,
        ultimate_score=ultimate_score,
        mouse_lock_score=mouse_lock_score,
    )


def distance(a: Landmark, b: Landmark) -> float:
    return hypot(a.x - b.x, a.y - b.y)


class PoseDetector:
    def __init__(self) -> None:
        try:
            import mediapipe as mp
        except ImportError as exc:
            raise RuntimeError("mediapipe is required for webcam pose detection.") from exc
        self._mp = mp
        self._pose = mp.solutions.pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._previous: dict[str, Landmark] | None = None

    def detect(self, bgr_frame) -> PoseMetrics | None:
        cv2 = __import__("cv2")
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        result = self._pose.process(rgb)
        if not result.pose_landmarks:
            self._previous = None
            return None
        points = result.pose_landmarks.landmark
        pose = self._mp.solutions.pose.PoseLandmark
        current = {
            "left_shoulder": _from_mp(points[pose.LEFT_SHOULDER]),
            "right_shoulder": _from_mp(points[pose.RIGHT_SHOULDER]),
            "left_wrist": _from_mp(points[pose.LEFT_WRIST]),
            "right_wrist": _from_mp(points[pose.RIGHT_WRIST]),
            "nose": _from_mp(points[pose.NOSE]),
            "left_hip": _from_mp(points[pose.LEFT_HIP]),
            "right_hip": _from_mp(points[pose.RIGHT_HIP]),
        }
        metrics = landmarks_to_metrics(current, self._previous)
        self._previous = current
        return metrics


def _from_mp(point) -> Landmark:
    return Landmark(float(point.x), float(point.y))
