from alarm import FallAlarm


def run(alarm, pattern, step=0.1):
    return [e for i, d in enumerate(pattern) if (e := alarm.update(d, i * step))]


def test_short_detection_is_ignored():
    assert run(FallAlarm(), [1] * 8 + [0] * 40) == []


def test_persistent_fall_alerts_once_and_clears():
    assert run(FallAlarm(), [1] * 40 + [0] * 40) == ["ALERT", "CLEAR"]


def test_missed_frames_do_not_reset():
    assert run(FallAlarm(), ([1] * 5 + [0] * 2) * 4) == ["ALERT"]


def test_isolated_detections_do_not_add_up():
    assert run(FallAlarm(), ([1] + [0] * 9) * 10) == []
