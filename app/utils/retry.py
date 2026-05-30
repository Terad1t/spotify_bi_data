"""Reusable retry helpers for external API calls."""

from __future__ import annotations

from tenacity import retry, retry_if_exception, stop_after_attempt, wait_fixed


def _should_retry(exception: Exception) -> bool:
    """Retry transient failures, but not forbidden or missing Spotify resources."""
    http_status = getattr(exception, "http_status", None)
    if http_status in {403, 404}:
        return False
    return True


def api_retry(max_attempts: int, wait_seconds: int):
    """Build a retry decorator for transient API failures."""
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_fixed(wait_seconds),
        retry=retry_if_exception(_should_retry),
        reraise=True,
    )
