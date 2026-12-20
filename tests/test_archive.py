"""Вікно звернень після оновлення: саме в цьому стані впав GET /items."""

from app.archive import SAMPLE_EVERY, WINDOW_SECONDS, RecentWindow


def expired_window() -> RecentWindow:
    window = RecentWindow()
    # Не чекаємо дев'яносто секунд: зсуваємо початок вікна в минуле.
    window._started -= WINDOW_SECONDS + 1
    return window


def test_window_survives_rotation():
    window = expired_window()
    results = [window.observe(5) for _ in range(SAMPLE_EVERY * 3)]
    assert [value for value in results if value is not None] == [5.0, 5.0, 5.0]


def test_average_after_rotation_uses_new_values():
    window = expired_window()
    window._seen = [100, 100]
    assert window.observe(4) is None
    assert window.observe(6) is None
    assert window.observe(8) == 5.0


def test_empty_window_returns_none():
    window = RecentWindow()
    window._calls = SAMPLE_EVERY - 1
    assert window.observe(3) is None
