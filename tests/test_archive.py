from app.archive import RecentWindow


def test_recent_window_starts_a_new_sample_after_rotation(monkeypatch) -> None:
    times = iter([0.0, 90.0, 90.1, 90.2])
    monkeypatch.setattr("app.archive.time.monotonic", lambda: next(times))

    window = RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None
    assert window.observe(30) == 15.0
