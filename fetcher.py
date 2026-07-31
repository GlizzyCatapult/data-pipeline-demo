"""API data fetching module with rate limiting and retries."""

from __future__ import annotations

import time
from typing import Any

import requests


class RateLimiter:
    """Simple token-bucket rate limiter for API calls."""

    def __init__(self, calls_per_second: float = 1.0) -> None:
        self._min_interval = 1.0 / calls_per_second
        self._last_call = 0.0

    def wait(self) -> None:
        elapsed = time.monotonic() - self._last_call
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_call = time.monotonic()


def safe_request(url: str, params: dict | None = None, headers: dict | None = None,
                 max_retries: int = 3, timeout: int = 30,
                 limiter: RateLimiter | None = None) -> dict[str, Any]:
    if limiter:
        limiter.wait()
    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            last_error = e
            if attempt < max_retries:
                wait_time = 2 ** attempt
                print(f"   Retry {attempt}/{max_retries} after {wait_time}s: {e}")
                time.sleep(wait_time)
    raise last_error