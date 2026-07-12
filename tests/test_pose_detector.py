from samurai_controller.pose_detector import Landmark, landmarks_to_metrics


def make_landmarks(**overrides):
    base = {
        "left_shoulder": Landmark(0.40, 0.45),
        "right_shoulder": Landmark(0.60, 0.45),
        "left_wrist": Landmark(0.38, 0.45),
        "right_wrist": Landmark(0.62, 0.45),
        "nose": Landmark(0.50, 0.30),
        "left_hip": Landmark(0.45, 0.80),
        "right_hip": Landmark(0.55, 0.80),
    }
    base.update(overrides)
    return base


def test_right_wrist_displacement_sets_swing_speed():
    previous = make_landmarks(right_wrist=Landmark(0.60, 0.45))
    current = make_landmarks(right_wrist=Landmark(0.95, 0.45))

    metrics = landmarks_to_metrics(current, previous)

    assert metrics.right_swing_speed > 0.75


def test_left_wrist_displacement_sets_swing_speed():
    previous = make_landmarks(left_wrist=Landmark(0.40, 0.45))
    current = make_landmarks(left_wrist=Landmark(0.05, 0.45))

    metrics = landmarks_to_metrics(current, previous)

    assert metrics.left_swing_speed > 0.75


def test_upward_torso_motion_sets_jump_rise():
    previous = make_landmarks(
        left_shoulder=Landmark(0.40, 0.50),
        right_shoulder=Landmark(0.60, 0.50),
        left_hip=Landmark(0.45, 0.85),
        right_hip=Landmark(0.55, 0.85),
    )
    current = make_landmarks(
        left_shoulder=Landmark(0.40, 0.39),
        right_shoulder=Landmark(0.60, 0.39),
        left_hip=Landmark(0.45, 0.74),
        right_hip=Landmark(0.55, 0.74),
    )

    metrics = landmarks_to_metrics(current, previous)

    assert metrics.jump_rise > 0.55


def test_raised_close_wrists_sets_guard_score():
    landmarks = make_landmarks(
        left_wrist=Landmark(0.48, 0.32),
        right_wrist=Landmark(0.52, 0.32),
    )

    metrics = landmarks_to_metrics(landmarks, None)

    assert metrics.guard_score == 1.0


def test_both_wrists_above_head_sets_ultimate_score():
    landmarks = make_landmarks(
        left_wrist=Landmark(0.40, 0.10),
        right_wrist=Landmark(0.60, 0.10),
    )

    metrics = landmarks_to_metrics(landmarks, None)

    assert metrics.ultimate_score == 1.0
