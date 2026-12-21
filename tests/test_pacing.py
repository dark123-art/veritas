from veritas.llm.pacing import RateLimiter


def test_limiter_spaces_requests_under_cap():
    now = [0.0]
    sleeps = []

    def sleep(d):
        sleeps.append(d)
        now[0] += d

    lim = RateLimiter(3, clock=lambda: now[0], sleep=sleep)
    for _ in range(3):
        assert lim.acquire() == 0.0
    assert not sleeps
    lim.acquire()  # 4th must wait for the first to leave the 60 s window
    assert sum(sleeps) >= 60.0
    starts = list(lim._starts)
    assert max(1 for s in starts if starts[-1] - s < 60) <= 3


def test_limiter_rejects_bad_rate():
    import pytest
    with pytest.raises(ValueError):
        RateLimiter(0)
