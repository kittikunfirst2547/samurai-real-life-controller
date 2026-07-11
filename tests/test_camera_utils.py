from samurai_controller.camera_utils import CameraOpenError, open_first_camera


class FakeCapture:
    def __init__(self, opened):
        self.opened = opened
        self.released = False
        self.set_calls = []

    def isOpened(self):
        return self.opened

    def set(self, prop, value):
        self.set_calls.append((prop, value))

    def release(self):
        self.released = True


class FakeCv2:
    CAP_PROP_FRAME_WIDTH = 3
    CAP_PROP_FRAME_HEIGHT = 4

    def __init__(self, opened_by_index):
        self.opened_by_index = opened_by_index
        self.captures = []

    def VideoCapture(self, index):
        capture = FakeCapture(self.opened_by_index.get(index, False))
        self.captures.append((index, capture))
        return capture


def test_open_first_camera_falls_back_to_next_available_index():
    cv2 = FakeCv2({0: False, 1: True})

    capture, index = open_first_camera(cv2, candidate_indices=[0, 1], width=640, height=480)

    assert index == 1
    assert capture.isOpened()
    assert cv2.captures[0][1].released is True
    assert capture.set_calls == [(3, 640), (4, 480)]


def test_open_first_camera_raises_actionable_error_when_none_open():
    cv2 = FakeCv2({0: False, 1: False})

    try:
        open_first_camera(cv2, candidate_indices=[0, 1], width=640, height=480)
    except CameraOpenError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected CameraOpenError")

    assert "Could not open a camera" in message
    assert "Windows Settings > Privacy & security > Camera" in message
    assert "0, 1" in message
    assert all(capture.released for _, capture in cv2.captures)
