from samurai_controller.input_sender import InputSender
from samurai_controller.motion_logic import ActionEvent


class FakeDriver:
    def __init__(self):
        self.calls = []

    def tap(self, input_name):
        self.calls.append(("tap", input_name))

    def hold(self, input_name):
        self.calls.append(("hold", input_name))

    def release(self, input_name):
        self.calls.append(("release", input_name))


def test_dry_run_logs_events_without_calling_driver():
    driver = FakeDriver()
    sender = InputSender(driver=driver, dry_run=True, focus_checker=lambda: True)

    logs = sender.send_events([ActionEvent("tap", "m1"), ActionEvent("hold", "f")])

    assert logs == ["DRY tap m1", "DRY hold f"]
    assert driver.calls == []


def test_dry_run_can_start_without_driver():
    sender = InputSender(driver=None, dry_run=True, focus_checker=lambda: True)

    logs = sender.send_events([ActionEvent("tap", "m1")])

    assert logs == ["DRY tap m1"]


def test_live_mode_sends_events_when_focused():
    driver = FakeDriver()
    sender = InputSender(driver=driver, dry_run=False, focus_checker=lambda: True)

    logs = sender.send_events([
        ActionEvent("tap", "m2"),
        ActionEvent("hold", "f"),
        ActionEvent("release", "f"),
    ])

    assert logs == ["SENT tap m2", "SENT hold f", "SENT release f"]
    assert driver.calls == [("tap", "m2"), ("hold", "f"), ("release", "f")]


def test_hold_tap_event_holds_and_releases_key():
    driver = FakeDriver()
    sleeps = []
    sender = InputSender(
        driver=driver,
        dry_run=False,
        focus_checker=lambda: True,
        sleeper=sleeps.append,
        hold_tap_seconds=0.08,
    )

    logs = sender.send_events([ActionEvent("hold_tap", "space")])

    assert logs == ["SENT hold_tap space"]
    assert driver.calls == [("hold", "space"), ("release", "space")]
    assert sleeps == [0.08]


def test_live_mode_blocks_events_when_not_focused():
    driver = FakeDriver()
    sender = InputSender(driver=driver, dry_run=False, focus_checker=lambda: False)

    logs = sender.send_events([ActionEvent("tap", "q")])

    assert logs == ["BLOCKED tap q"]
    assert driver.calls == []


def test_toggle_dry_run_switches_mode():
    sender = InputSender(driver=FakeDriver(), dry_run=True, focus_checker=lambda: True)

    first = sender.toggle_dry_run()
    second = sender.toggle_dry_run()

    assert first is False
    assert second is True
