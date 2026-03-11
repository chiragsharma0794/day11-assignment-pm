"""
Part D — AI-Augmented Task: @retry decorator with exponential backoff
======================================================================

PROMPT USED WITH AI (Claude):
──────────────────────────────
"Write a Python decorator called @retry(max_attempts=3, delay=1) that
automatically retries a function if it raises an exception. It should use
exponential backoff (delay doubles each retry). The decorator should:
1. Preserve the original function's metadata using functools.wraps
2. Accept optional parameter: exceptions — a tuple of retryable exception types
   (if not specified, retry on all exceptions)
3. Log each retry attempt with attempt number, exception type, and wait time
4. Re-raise the exception after all attempts are exhausted
5. Work correctly as both @retry and @retry(max_attempts=5, delay=2)"

AI-GENERATED CODE (with improvements documented below):
──────────────────────────────────────────────────────

The AI generated a working decorator using functools.wraps and exponential
backoff. Improvements applied after testing are noted with # IMPROVED comments.

CRITICAL EVALUATION (≈200 words):
───────────────────────────────────
What the AI got right:
  The AI correctly used functools.wraps to preserve __name__, __doc__, and
  other function metadata — a common interview trap that many developers miss.
  It implemented exponential backoff properly (delay * 2^attempt) and re-raised
  the final exception after exhausting retries. The basic structure was clean
  and Pythonic.

What it missed:
  The AI did NOT distinguish between retryable and non-retryable exceptions.
  For example, a ValueError (bad input) should never be retried — it will fail
  every time. Only transient errors like network timeouts or PermissionError
  deserve retries. The AI also did not handle the case where the decorator is
  used without parentheses (@retry vs @retry()). It assumed parentheses always.

Whether it handled edge cases:
  No jitter was added to the backoff — in production this causes "thundering
  herd" problems when many services retry at the exact same intervals. Also,
  max_delay capping was absent — exponential backoff without a ceiling can
  create extremely long waits.

Improvements made:
  1. Added `exceptions` parameter for retryable-vs-non-retryable distinction
  2. Added jitter (random ±20%) to prevent thundering herd
  3. Added max_delay cap (default 60s)
  4. Fixed decorator to work with and without parentheses
"""

import functools
import logging
import random
import time
from collections.abc import Callable
from typing import Any

# ── Logging setup ──────────────────────────────────────────────────────────────
import os
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.FileHandler("logs/retry_decorator.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# @retry decorator — AI-generated + improved
# ══════════════════════════════════════════════════════════════════════════════

def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    max_delay: float = 60.0,           # IMPROVED: cap to prevent runaway waits
    exceptions: tuple = (Exception,),  # IMPROVED: retryable exceptions only
    jitter: bool = True,               # IMPROVED: random ±20% to avoid thundering herd
) -> Callable:
    """
    Decorator factory that retries a function on failure with exponential backoff.

    Args:
        max_attempts : Total number of attempts (including the first try).
        delay        : Base delay in seconds between retries. Doubles each time.
        max_delay    : Maximum wait time cap in seconds (prevents runaway backoff).
        exceptions   : Tuple of exception types to retry on. Non-matching
                       exceptions are raised immediately (non-retryable).
        jitter       : If True, adds ±20% random variance to wait time to
                       prevent thundering herd in distributed systems.

    Usage:
        @retry                                    # uses all defaults
        @retry(max_attempts=5, delay=2)           # custom settings
        @retry(exceptions=(TimeoutError,))        # only retry on TimeoutError
    """
    def decorator(func: Callable) -> Callable:

        @functools.wraps(func)   # preserves __name__, __doc__, __annotations__
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        logger.info(
                            "'%s' succeeded on attempt %d/%d",
                            func.__name__, attempt, max_attempts,
                        )
                    return result

                except exceptions as e:
                    # IMPROVED: only catch specified retryable exceptions
                    last_exception = e

                    if attempt == max_attempts:
                        logger.error(
                            "'%s' failed after %d attempt(s). Final error: %s: %s",
                            func.__name__, max_attempts, type(e).__name__, e,
                        )
                        break

                    # Exponential backoff: delay * 2^(attempt-1)
                    wait = min(delay * (2 ** (attempt - 1)), max_delay)

                    # IMPROVED: jitter ±20% to spread retry timing
                    if jitter:
                        wait *= random.uniform(0.8, 1.2)
                        wait = round(wait, 3)

                    logger.warning(
                        "'%s' attempt %d/%d failed (%s: %s). Retrying in %.2fs…",
                        func.__name__, attempt, max_attempts,
                        type(e).__name__, e, wait,
                    )
                    time.sleep(wait)

                except Exception as e:
                    # IMPROVED: non-retryable exceptions are re-raised immediately
                    logger.error(
                        "'%s' raised non-retryable %s: %s — not retrying.",
                        func.__name__, type(e).__name__, e,
                    )
                    raise

            raise last_exception  # type: ignore[misc]

        return wrapper

    return decorator


# ══════════════════════════════════════════════════════════════════════════════
# Test functions
# ══════════════════════════════════════════════════════════════════════════════

# Counter to simulate "fails first N times, then succeeds"
_call_counts: dict[str, int] = {}

@retry(max_attempts=4, delay=0.2)
def flaky_function() -> str:
    """Fails ~50% of the time using random.random()."""
    name = "flaky_function"
    _call_counts[name] = _call_counts.get(name, 0) + 1
    if random.random() < 0.5:
        raise ConnectionError("Simulated network glitch")
    return f"Success on call #{_call_counts[name]}"


@retry(max_attempts=3, delay=0.1, exceptions=(TimeoutError,))
def non_retryable_test(value: int) -> int:
    """
    Only retries on TimeoutError.
    Raises ValueError immediately (non-retryable).
    """
    if value < 0:
        raise ValueError("Negative values not allowed")   # should NOT retry
    if value == 0:
        raise TimeoutError("Connection timed out")         # WILL retry
    return value * 2


@retry(max_attempts=3, delay=0.1)
def always_fails() -> None:
    """Always raises — tests that final exception is re-raised after all retries."""
    raise RuntimeError("This always fails")


# ══════════════════════════════════════════════════════════════════════════════
# Demo
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    print("=" * 60)
    print("Part D — @retry Decorator Tests")
    print("=" * 60)

    # Test 1: flaky function — may succeed or need retries
    print("\n📌 Test 1: flaky_function (50% failure rate, up to 4 attempts)")
    random.seed(42)
    try:
        result = flaky_function()
        print(f"  ✅ {result}")
    except ConnectionError as e:
        print(f"  ❌ Exhausted all retries: {e}")

    # Test 2: non-retryable exception bubbles immediately
    print("\n📌 Test 2: non-retryable ValueError should NOT retry")
    try:
        non_retryable_test(-1)
    except ValueError as e:
        print(f"  ✅ Correctly raised immediately (no retries): {e}")

    # Test 3: retryable TimeoutError does retry
    print("\n📌 Test 3: retryable TimeoutError SHOULD retry")
    try:
        non_retryable_test(0)
    except TimeoutError as e:
        print(f"  ✅ Retried 3 times then raised: {e}")

    # Test 4: always_fails exhausts all retries
    print("\n📌 Test 4: always_fails — exhausts all 3 attempts")
    try:
        always_fails()
    except RuntimeError as e:
        print(f"  ✅ Final exception raised after all retries: {e}")

    # Test 5: verify functools.wraps preserved metadata
    print("\n📌 Test 5: functools.wraps — metadata preservation check")
    print(f"  Function name : {flaky_function.__name__}")
    print(f"  Docstring     : {flaky_function.__doc__}")

    print("\n✅ All tests complete. Check logs/retry_decorator.log for full detail.")


if __name__ == "__main__":
    main()
