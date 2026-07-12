from samurai_controller.motion_logic import MotionLogic, PoseMetrics


def test_fast_left_swing_triggers_light_attack():
    logic = MotionLogic()

    events = logic.update(PoseMetrics(left_swing_speed=1.0), now=1.0)

    assert [(event.kind, event.input_name) for event in events] == [("tap", "m1")]


def test_fast_right_swing_triggers_heavy_attack():
    logic = MotionLogic()

    events = logic.update(PoseMetrics(right_swing_speed=1.0), now=1.0)

    assert [(event.kind, event.input_name) for event in events] == [("tap", "m2")]


def test_heavy_attack_suppresses_light_attack_when_both_match():
    logic = MotionLogic()

    events = logic.update(PoseMetrics(left_swing_speed=1.0, right_swing_speed=1.0), now=1.0)

    assert [(event.kind, event.input_name) for event in events] == [("tap", "m2")]


def test_right_arm_extension_alone_does_not_trigger_heavy_attack():
    logic = MotionLogic()

    events = logic.update(PoseMetrics(right_extension=1.0), now=1.0)

    assert events == []


def test_guard_starts_block_after_hold_and_releases_when_lowered():
    logic = MotionLogic(block_hold_seconds=0.25)

    assert logic.update(PoseMetrics(guard_score=1.0), now=1.0) == []
    events = logic.update(PoseMetrics(guard_score=1.0), now=1.3)
    release = logic.update(PoseMetrics(guard_score=0.0), now=1.4)

    assert [(event.kind, event.input_name) for event in events] == [("hold", "f")]
    assert [(event.kind, event.input_name) for event in release] == [("release", "f")]


def test_short_guard_pulse_triggers_parry():
    logic = MotionLogic(block_hold_seconds=0.4)

    logic.update(PoseMetrics(guard_score=1.0), now=1.0)
    events = logic.update(PoseMetrics(guard_score=0.0), now=1.2)

    assert [(event.kind, event.input_name) for event in events] == [("tap", "f")]


def test_crouch_body_drop_triggers_q_dodge():
    logic = MotionLogic()

    events = logic.update(PoseMetrics(body_drop=0.8), now=1.0)

    assert [(event.kind, event.input_name) for event in events] == [("tap", "q")]


def test_lock_jump_ultimate_and_mouse_lock_gestures():
    logic = MotionLogic()

    lock_events = logic.update(PoseMetrics(left_extension=1.0), now=1.0)
    jump_events = logic.update(PoseMetrics(jump_rise=0.8), now=2.0)
    ult_events = logic.update(PoseMetrics(ultimate_score=1.0), now=3.0)
    mouse_lock_events = logic.update(PoseMetrics(mouse_lock_score=1.0), now=4.0)

    assert [(event.kind, event.input_name) for event in lock_events] == [("tap", "t")]
    assert [(event.kind, event.input_name) for event in jump_events] == [("hold_tap", "space")]
    assert [(event.kind, event.input_name) for event in ult_events] == [("tap", "r")]
    assert [(event.kind, event.input_name) for event in mouse_lock_events] == [("tap", "ctrl")]


def test_cooldown_prevents_repeated_light_attack_until_rearmed():
    logic = MotionLogic(action_cooldown_seconds=0.5)

    first = logic.update(PoseMetrics(left_swing_speed=1.0), now=1.0)
    repeated = logic.update(PoseMetrics(left_swing_speed=1.0), now=1.2)
    logic.update(PoseMetrics(left_swing_speed=0.0), now=1.3)
    rearmed = logic.update(PoseMetrics(left_swing_speed=1.0), now=1.6)

    assert [(event.kind, event.input_name) for event in first] == [("tap", "m1")]
    assert repeated == []
    assert [(event.kind, event.input_name) for event in rearmed] == [("tap", "m1")]
