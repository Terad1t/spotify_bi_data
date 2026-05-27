"""Reusable retry helpers for external API calls."""

from __future__ import annotations

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed


def api_retry(max_attempts: int, wait_seconds: int):
    """Build a retry decorator for transient API failures."""
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_fixed(wait_seconds),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
