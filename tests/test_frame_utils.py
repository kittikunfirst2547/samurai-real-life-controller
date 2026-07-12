from samurai_controller.frame_utils import mirror_display_frame


class FakeCv2:
    def __init__(self):
        self.calls = []

    def flip(self, frame, flip_code):
        self.calls.append((frame, flip_code))
        return f"flipped:{frame}:{flip_code}"


def test_mirror_display_frame_flips_horizontally_when_enabled():
    cv2 = FakeCv2()

    result = mirror_display_frame(cv2, "frame", enabled=True)

    assert result == "flipped:frame:1"
    assert cv2.calls == [("frame", 1)]


def test_mirror_display_frame_returns_original_when_disabled():
    cv2 = FakeCv2()

    result = mirror_display_frame(cv2, "frame", enabled=False)

    assert result == "frame"
    assert cv2.calls == []
