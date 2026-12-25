"""One poller for all controls (data-model.md Snapshot)."""

import threading
import time

from elite_controller.application.monitor import Monitor
from elite_controller.domain.reading import Controller
from tests.application.fakes import FakeLog, FakeSource

ON = Controller("aaaaaaaa", "ELITE 2", True, 93, None)
OFF = Controller("aaaaaaaa", "ELITE 2", False, 93, None)


def test_no_reads_without_controls():
    source = FakeSource(ON)
    monitor = Monitor(source, FakeLog())
    assert monitor.run_once() is False and source.reads == 0 and monitor.snapshot is None


def test_one_read_serves_every_control():
    source, calls = FakeSource(ON), []
    monitor = Monitor(source, FakeLog())
    monitor.subscribe("a", lambda: calls.append("a"))
    monitor.subscribe("b", lambda: calls.append("b"))
    assert monitor.run_once() is True
    assert source.reads == 1 and calls == ["a", "b"]
    assert monitor.snapshot.controllers == (ON,) and monitor.snapshot.failed is False


def test_a_failure_keeps_the_last_controllers_and_recovers():
    source, log = FakeSource(ON), FakeLog()
    monitor = Monitor(source, log)
    monitor.subscribe("a", lambda: None)
    monitor.run_once()
    source.fail = "cfgmgr32 error 0x1f"
    monitor.run_once()
    monitor.run_once()
    assert monitor.snapshot.failed and monitor.snapshot.controllers == (ON,)
    assert [m for level, m in log.lines if level == "warning"] == ["read failed: cfgmgr32 error 0x1f"]
    source.fail = None
    monitor.run_once()
    assert not monitor.snapshot.failed and ("info", "read works again") in log.lines


def test_a_first_failure_has_no_controllers():
    source = FakeSource()
    source.fail = "x"
    monitor = Monitor(source, FakeLog())
    monitor.subscribe("a", lambda: None)
    monitor.run_once()
    assert monitor.snapshot.failed and monitor.snapshot.controllers == ()


def test_an_unexpected_error_is_a_failed_read():
    class Broken:
        interval = 1.0

        def read(self):
            raise ZeroDivisionError("secret 0123456789AB")

    log = FakeLog()
    monitor = Monitor(Broken(), log)
    monitor.subscribe("a", lambda: None)
    monitor.run_once()
    assert monitor.snapshot.failed and "0123456789AB" not in str(log.lines) and "ZeroDivisionError" in str(log.lines)


def test_changes_are_logged_once_with_the_short_id_only():
    source, log = FakeSource(ON), FakeLog()
    monitor = Monitor(source, log)
    monitor.subscribe("a", lambda: None)
    monitor.run_once()
    monitor.run_once()
    source.controllers = (OFF,)
    monitor.run_once()
    source.controllers = ()
    monitor.run_once()
    assert [m for _, m in log.lines] == [
        "controllers: ELITE 2 aaaaaaaa on 93%",
        "controllers: ELITE 2 aaaaaaaa off 93%",
        "controllers: none",
    ]


def test_read_now_reports_the_result():
    source, results = FakeSource(ON), []
    monitor = Monitor(source, FakeLog())
    monitor.subscribe("a", lambda: None)
    monitor.read_now(results.append)
    monitor.run_once()
    source.fail = "x"
    monitor.read_now(results.append)
    monitor.run_once()
    monitor.run_once()
    assert results == [True, False]


def test_a_request_without_a_visible_control_is_still_answered():
    results = []
    monitor = Monitor(FakeSource(ON), FakeLog())
    monitor.read_now(results.append)
    assert monitor.run_once() is True and results == [True]


def test_the_last_control_leaving_forgets_the_reading():
    monitor = Monitor(FakeSource(ON), FakeLog())
    monitor.subscribe("a", lambda: None)
    monitor.run_once()
    monitor.unsubscribe("a")
    monitor.unsubscribe("a")
    assert monitor.snapshot is None


def test_a_control_leaving_during_a_read_leaves_nothing_behind():
    source = FakeSource(ON)
    monitor = Monitor(source, FakeLog())
    monitor.subscribe("a", lambda: None)
    original = source.read

    def read():
        monitor.unsubscribe("a")
        return original()

    source.read = read
    monitor.run_once()
    assert monitor.snapshot is None


def test_one_failing_callback_does_not_stop_the_others():
    log, calls = FakeLog(), []
    monitor = Monitor(FakeSource(ON), log)
    monitor.subscribe("a", lambda: 1 / 0)
    monitor.subscribe("b", lambda: calls.append("b"))
    monitor.read_now(lambda ok: 1 / 0)
    monitor.run_once()
    assert calls == ["b"] and sum(level == "error" for level, _ in log.lines) == 2


def test_the_thread_reads_at_once_and_stops():
    source, seen = FakeSource(ON), threading.Event()
    source.interval = 30.0  # only the wake-up can explain a quick read
    monitor = Monitor(source, FakeLog())
    monitor.start()
    time.sleep(0.05)
    assert source.reads == 0
    monitor.subscribe("a", seen.set)
    assert seen.wait(5)
    seen.clear()
    monitor.read_now()
    assert seen.wait(5)
    monitor.stop()
    assert not monitor.running


def test_the_thread_repeats_at_the_interval():
    source, enough = FakeSource(ON), threading.Event()
    source.interval = 0.01
    monitor = Monitor(source, FakeLog())
    monitor.subscribe("a", lambda: source.reads >= 3 and enough.set())
    monitor.start()
    assert enough.wait(5)
    monitor.stop()
