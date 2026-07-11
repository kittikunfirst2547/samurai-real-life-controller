from samurai_controller.app import check_runtime


def test_check_runtime_reports_ready_with_fake_dependencies():
    messages = []

    ok = check_runtime(
        pose_factory=lambda: object(),
        driver_factory=lambda: object(),
        write=messages.append,
    )

    assert ok is True
    assert messages == ["Pose detector: ok", "Input driver: ok"]


def test_check_runtime_reports_failure():
    messages = []

    def broken_pose():
        raise RuntimeError("pose failed")

    ok = check_runtime(
        pose_factory=broken_pose,
        driver_factory=lambda: object(),
        write=messages.append,
    )

    assert ok is False
    assert messages == ["Pose detector: pose failed"]
