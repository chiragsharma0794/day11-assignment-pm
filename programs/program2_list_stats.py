"""
Part A — Program 2: List Statistics Calculator (Refactored from Day 9)
=======================================================================
BEFORE (Day 9 — no error handling):
    numbers = input("Enter numbers separated by commas: ").split(",")
    nums = [int(n) for n in numbers]
    print(f"Sum: {sum(nums)}, Avg: {sum(nums)/len(nums)}")

AFTER (Day 11 — bulletproof version):
  ✔ Handles empty input, non-numeric values, division by zero
  ✔ Custom EmptyListError
  ✔ Full try / except / else / finally
  ✔ Logs errors to logs/list_stats.log
"""

import logging
from pathlib import Path
from statistics import mean, median, stdev, StatisticsError

# ── Logging setup ──────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.FileHandler("logs/list_stats.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ── Custom Exceptions ──────────────────────────────────────────────────────────
class EmptyListError(ValueError):
    """Raised when the user provides an empty list or all-whitespace input."""

    def __init__(self) -> None:
        super().__init__("Cannot compute statistics on an empty list.")


class ListParseError(ValueError):
    """
    Raised when one or more tokens cannot be converted to a number.

    Attributes:
        bad_tokens -- list of tokens that failed conversion
    """

    def __init__(self, bad_tokens: list[str]) -> None:
        self.bad_tokens = bad_tokens
        super().__init__(
            f"Non-numeric value(s) found: {bad_tokens}. "
            "All entries must be integers or decimals."
        )


# ── Parsing & validation ───────────────────────────────────────────────────────
def parse_numbers(raw: str) -> list[float]:
    """
    Parse a comma-separated string into a list of floats.

    Raises:
        EmptyListError   — if raw is blank after stripping
        ListParseError   — if any token is non-numeric
    """
    stripped = raw.strip()
    if not stripped:
        raise EmptyListError()

    tokens = [t.strip() for t in stripped.split(",")]
    bad: list[str] = []
    numbers: list[float] = []

    for token in tokens:
        try:
            numbers.append(float(token))
        except ValueError:
            bad.append(token)

    if bad:
        raise ListParseError(bad)

    return numbers


# ── Stats calculation ──────────────────────────────────────────────────────────
def compute_stats(numbers: list[float]) -> dict:
    """
    Compute summary statistics. Returns dict with all stats.
    StatisticsError from stdev is handled gracefully (need ≥2 values).
    """
    result = {
        "count": len(numbers),
        "total": sum(numbers),
        "minimum": min(numbers),
        "maximum": max(numbers),
        "mean": mean(numbers),
        "median": median(numbers),
        "std_dev": None,
    }

    try:
        result["std_dev"] = round(stdev(numbers), 4)
    except StatisticsError:
        # stdev requires at least 2 data points
        result["std_dev"] = "N/A (need ≥ 2 values)"

    return result


# ── Display ────────────────────────────────────────────────────────────────────
def display_stats(stats: dict) -> None:
    print("\n  📊 Statistics:")
    print(f"     Count   : {stats['count']}")
    print(f"     Sum     : {stats['total']:.2f}")
    print(f"     Min     : {stats['minimum']:.2f}")
    print(f"     Max     : {stats['maximum']:.2f}")
    print(f"     Mean    : {stats['mean']:.2f}")
    print(f"     Median  : {stats['median']:.2f}")
    print(f"     Std Dev : {stats['std_dev']}")


# ── Input loop ─────────────────────────────────────────────────────────────────
def run() -> None:
    print("=" * 55)
    print("  List Statistics Calculator — Day 11 Edition")
    print("=" * 55)
    print("  Enter numbers separated by commas, e.g.: 10, 20, 30.5")

    while True:
        raw = input("\nEnter numbers (or 'q' to quit): ").strip()

        if raw.lower() == "q":
            print("Goodbye!")
            logger.info("User exited.")
            break

        try:
            numbers = parse_numbers(raw)
            stats = compute_stats(numbers)

        except EmptyListError as e:
            print(f"  ❌ {e}")
            logger.warning("EmptyListError: user submitted blank input.")

        except ListParseError as e:
            print(f"  ❌ {e}")
            logger.warning("ListParseError: bad_tokens=%s | raw=%r", e.bad_tokens, raw)

        except Exception as e:
            print("  ❌ Unexpected error. Please try again.")
            logger.error("Unexpected error: %s", e, exc_info=True)

        else:
            # Only runs if no exception was raised
            display_stats(stats)
            logger.info(
                "Stats computed successfully: count=%d, mean=%.2f",
                stats["count"],
                stats["mean"],
            )
            break

        finally:
            # Always logs the raw input for audit trail
            logger.debug("Input processed: raw=%r", raw)


if __name__ == "__main__":
    run()
