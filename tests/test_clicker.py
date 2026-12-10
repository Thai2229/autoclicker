import threading
import time

import pytest

import autoclicker
from autoclicker import Clicker


class FakeMouse:
    def __init__(self):
        self.clicks = []

    def click(self, button):
        self.clicks.append(button)


class FakeSleep:
    """Records durations and yields briefly so the loop does not spin hot."""

    def __init__(self):
        self.calls = []

    def __call__(self, seconds):
        self.calls.append(seconds)
        time.sleep(0.001)


def wait_until(predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.001)
    return predicate()


@pytest.fixture
def mouse():
    return FakeMouse()


@pytest.fixture
def fake_sleep():
    return FakeSleep()


@pytest.fixture
def clicker(mouse, fake_sleep):
    c = Clicker(mouse, "LEFT", sleep=fake_sleep)
    yield c
    c.stop()


def test_stop_key_name_is_f6():
    assert autoclicker.STOP_KEY_NAME == "F6"


@pytest.mark.parametrize("cps", [0, 101, "abc", -5, 0.5, 100.01, None, ""])
def test_start_rejects_invalid_cps(clicker, mouse, cps):
    with pytest.raises(ValueError):
        clicker.start(cps)
    assert clicker.running is False
    assert mouse.clicks == []


@pytest.mark.parametrize("cps", [1, 100, 2.5, "10"])
def test_start_accepts_valid_cps(clicker, cps):
    clicker.start(cps)
    assert clicker.running is True


def test_not_running_initially(clicker):
    assert clicker.running is False


def test_start_clicks_given_button_and_sleeps_one_over_cps(clicker, mouse, fake_sleep):
    clicker.start(4)
    assert wait_until(lambda: len(mouse.clicks) >= 3 and len(fake_sleep.calls) >= 3)
    clicker.stop()
    assert set(mouse.clicks) == {"LEFT"}
    assert set(fake_sleep.calls) == {0.25}


def test_numeric_string_cps_is_converted(clicker, fake_sleep):
    clicker.start("10")
    assert wait_until(lambda: len(fake_sleep.calls) >= 1)
    clicker.stop()
    assert set(fake_sleep.calls) == {0.1}


def test_stop_halts_clicking(clicker, mouse):
    clicker.start(100)
    assert wait_until(lambda: len(mouse.clicks) >= 2)
    clicker.stop()
    assert clicker.running is False
    time.sleep(0.02)  # let any in-flight iteration finish
    settled = len(mouse.clicks)
    time.sleep(0.05)
    assert len(mouse.clicks) == settled


def test_stop_when_not_running_is_safe(clicker):
    clicker.stop()
    clicker.stop()
    assert clicker.running is False


def test_toggle_starts_then_stops(clicker, mouse):
    clicker.toggle(50)
    assert clicker.running is True
    assert wait_until(lambda: len(mouse.clicks) >= 1)
    clicker.toggle(50)
    assert clicker.running is False


def test_toggle_with_invalid_cps_raises_and_stays_stopped(clicker):
    with pytest.raises(ValueError):
        clicker.toggle(0)
    assert clicker.running is False


def test_can_restart_after_stop(clicker, mouse):
    clicker.start(100)
    assert wait_until(lambda: len(mouse.clicks) >= 1)
    clicker.stop()
    time.sleep(0.02)
    before = len(mouse.clicks)
    clicker.start(100)
    assert wait_until(lambda: len(mouse.clicks) > before)


def test_double_start_does_not_spawn_second_thread(clicker, mouse):
    baseline = threading.active_count()
    clicker.start(100)
    assert wait_until(lambda: len(mouse.clicks) >= 1)
    after_first = threading.active_count()
    assert after_first == baseline + 1
    clicker.start(100)
    assert threading.active_count() == after_first


def test_background_thread_is_daemon(clicker, mouse):
    before = set(threading.enumerate())
    clicker.start(100)
    assert wait_until(lambda: len(mouse.clicks) >= 1)
    new_threads = set(threading.enumerate()) - before
    assert len(new_threads) == 1
    assert all(t.daemon for t in new_threads)


def test_double_start_keeps_original_rate(clicker, fake_sleep):
    clicker.start(4)
    clicker.start(50)
    assert wait_until(lambda: len(fake_sleep.calls) >= 2)
    clicker.stop()
    assert set(fake_sleep.calls) == {0.25}
