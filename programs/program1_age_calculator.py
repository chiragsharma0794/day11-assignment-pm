"""
Part A — Program 1: Age Calculator (Refactored from Day 8)
===========================================================
BEFORE (Day 8 — no error handling):
    age = int(input("Enter age: "))
    print(f"In 10 years: {age + 10}")

AFTER (Day 11 — bulletproof version):
  ✔ Specific ValueError for bad input
  ✔ Custom AgeValidationError for out-of-range values
  ✔ Full try / except / else / finally structure
  ✔ Logging errors to logs/age_calculator.log
  ✔ User-friendly messages on screen, details in log
"""

import logging
from pathlib import Path

# ── Logging setup ──────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.FileHandler("logs/age_calculator.log", encoding="utf-8"),
        # StreamHandler intentionally omitted — users see friendly print() messages
    ],
)
logger = logging.getLogger(__name__)


# ── Custom Exception ───────────────────────────────────────────────────────────
class AgeValidationError(ValueError):
    """
    Raised when a numeric age is outside the acceptable human range (0–150).

    Attributes:
        age     -- the invalid age value provided
        message -- explanation shown to the caller
    """

    def __init__(self, age: int) -> None:
        self.age = age
        self.message = f"Age must be between 0 and 150, got {age}"
        super().__init__(self.message)


# ── Core logic ─────────────────────────────────────────────────────────────────
def calculate_future_age(age: int, years: int = 10) -> dict:
    """
    Return a dict with future age stats given a valid current age.
    Raises AgeValidationError if age is out of range.
    """
    if age < 0 or age > 150:
        raise AgeValidationError(age)

    return {
        "current_age": age,
        "in_10_years": age + years,
        "birth_year_approx": 2026 - age,
        "is_minor": age < 18,
    }


# ── Input loop ─────────────────────────────────────────────────────────────────
def run() -> None:
    print("=" * 50)
    print("  Age Calculator — Day 11 Bulletproof Edition")
    print("=" * 50)

    attempts = 0

    while True:
        attempts += 1
        raw = input("\nEnter your age (or 'q' to quit): ").strip()

        if raw.lower() == "q":
            print("Goodbye!")
            logger.info("User exited after %d attempt(s).", attempts)
            break

        try:
            # Could raise ValueError if raw is not numeric
            age = int(raw)

            # Could raise AgeValidationError (our custom exception)
            result = calculate_future_age(age)

        except ValueError as e:
            # Catches both int() failure AND AgeValidationError (subclass of ValueError)
            user_msg = (
                f"'{raw}' is not a valid age."
                if not isinstance(e, AgeValidationError)
                else str(e)
            )
            print(f"  ❌ Invalid input: {user_msg}  Please try again.")
            logger.warning("Invalid input on attempt %d: %s | raw=%r", attempts, e, raw)

        except Exception as e:
            # Safety net — log full details, show generic message
            print("  ❌ An unexpected error occurred. Please try again.")
            logger.error("Unexpected error on attempt %d: %s", attempts, e, exc_info=True)

        else:
            # else runs ONLY when no exception was raised in try
            print(f"\n  ✅ Current age    : {result['current_age']}")
            print(f"     In 10 years    : {result['in_10_years']}")
            print(f"     Approx birth yr: {result['birth_year_approx']}")
            print(f"     Minor?         : {'Yes' if result['is_minor'] else 'No'}")
            logger.info("Success — age=%d processed on attempt %d", age, attempts)
            break

        finally:
            # finally ALWAYS runs — even after break/return
            logger.debug("Attempt %d completed (input=%r).", attempts, raw)


if __name__ == "__main__":
    run()
