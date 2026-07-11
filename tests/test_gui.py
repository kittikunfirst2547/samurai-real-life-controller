from samurai_controller.gui import check_gui_runtime


def test_check_gui_runtime_reports_gui_dependencies_and_core_ready():
    messages = []

    ok = check_gui_runtime(
        base_check=lambda write: (write("Pose detector: ok") or True),
        importers=[lambda: object(), lambda: object()],
        write=messages.append,
    )

    assert ok is True
    assert messages == [
        "GUI dependency: ok",
        "GUI dependency: ok",
        "Pose detector: ok",
    ]


def test_check_gui_runtime_stops_when_gui_dependency_is_missing():
    messages = []

    def missing_dependency():
        raise RuntimeError("customtkinter missing")

    ok = check_gui_runtime(
        base_check=lambda write: (write("Pose detector: ok") or True),
        importers=[missing_dependency],
        write=messages.append,
    )

    assert ok is False
    assert messages == ["GUI dependency: customtkinter missing"]
