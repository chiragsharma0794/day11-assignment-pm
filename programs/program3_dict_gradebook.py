"""
Part A — Program 3: Student Gradebook (Refactored from Day 10)
===============================================================
BEFORE (Day 10 — no error handling):
    grades = {}
    name = input("Student name: ")
    score = float(input("Score: "))
    grades[name] = score
    print(f"Average: {sum(grades.values()) / len(grades)}")

AFTER (Day 11 — bulletproof version):
  ✔ Custom exceptions: DuplicateStudentError, InvalidScoreError, GradebookEmptyError
  ✔ Exception chaining with  raise ... from e
  ✔ Full try / except / else / finally structure
  ✔ Logging with different levels (INFO, WARNING, ERROR)
"""

import logging
from pathlib import Path

# ── Logging setup ──────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

handler = logging.FileHandler("logs/gradebook.log", encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-8s | %(message)s"))
logger.addHandler(handler)


# ── Custom Exception Hierarchy ─────────────────────────────────────────────────
class GradebookError(Exception):
    """Base class for all gradebook-related exceptions."""


class DuplicateStudentError(GradebookError):
    """Raised when trying to add a student who already exists."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Student '{name}' already exists in the gradebook.")


class InvalidScoreError(GradebookError):
    """Raised when a score is outside the valid range (0–100)."""

    def __init__(self, score: float) -> None:
        self.score = score
        super().__init__(f"Score must be between 0 and 100, got {score}.")


class GradebookEmptyError(GradebookError):
    """Raised when an operation requires data but the gradebook is empty."""

    def __init__(self) -> None:
        super().__init__("Gradebook is empty. Add students first.")


# ── Gradebook class ────────────────────────────────────────────────────────────
class Gradebook:
    """In-memory student gradebook with validated operations."""

    def __init__(self) -> None:
        self._grades: dict[str, float] = {}

    def add_student(self, name: str, score: float) -> None:
        """
        Add a student with their score.

        Raises:
            DuplicateStudentError  — student already present
            InvalidScoreError      — score out of 0–100 range
        """
        name = name.strip().title()

        if not name:
            raise ValueError("Student name cannot be empty.")

        if name in self._grades:
            raise DuplicateStudentError(name)

        if not (0 <= score <= 100):
            raise InvalidScoreError(score)

        self._grades[name] = score
        logger.info("Added student: %s | score=%.1f", name, score)

    def get_average(self) -> float:
        """
        Calculate class average.

        Raises:
            GradebookEmptyError — if no students are recorded
        """
        if not self._grades:
            raise GradebookEmptyError()
        return sum(self._grades.values()) / len(self._grades)

    def get_grade_letter(self, score: float) -> str:
        thresholds = [(90, "A"), (80, "B"), (70, "C"), (60, "D")]
        for threshold, letter in thresholds:
            if score >= threshold:
                return letter
        return "F"

    def display(self) -> None:
        if not self._grades:
            print("  (gradebook is empty)")
            return
        print("\n  📋 Gradebook:")
        for name, score in sorted(self._grades.items()):
            grade = self.get_grade_letter(score)
            print(f"     {name:<20} {score:>6.1f}   [{grade}]")


# ── Input helpers ──────────────────────────────────────────────────────────────
def get_score_input(prompt: str) -> float:
    """
    Parse a float from user input.
    Uses exception chaining (raise ... from e) to attach original ValueError.
    """
    raw = input(prompt).strip()
    try:
        return float(raw)
    except ValueError as e:
        # Exception chaining: the new ValueError is linked to the original
        raise ValueError(
            f"'{raw}' is not a valid number. Please enter a numeric score."
        ) from e


# ── Main menu loop ─────────────────────────────────────────────────────────────
def run() -> None:
    gradebook = Gradebook()

    print("=" * 55)
    print("  Student Gradebook — Day 11 Edition")
    print("=" * 55)

    while True:
        print("\n  Options: [a] Add student  [v] View  [avg] Average  [q] Quit")
        choice = input("  Choice: ").strip().lower()

        if choice == "q":
            print("  Goodbye!")
            logger.info("Session ended. Total students: %d", len(gradebook._grades))
            break

        elif choice == "a":
            name = input("  Student name: ").strip()

            try:
                score = get_score_input("  Score (0–100): ")
                gradebook.add_student(name, score)

            except DuplicateStudentError as e:
                print(f"  ❌ {e}")
                logger.warning("Duplicate: %s", e)

            except InvalidScoreError as e:
                print(f"  ❌ {e}")
                logger.warning("InvalidScore: %s", e)

            except ValueError as e:
                # Catches both empty name and non-numeric score input
                print(f"  ❌ {e}")
                # __cause__ gives us the original chained exception
                if e.__cause__:
                    logger.warning("ValueError (chained from %s): %s", type(e.__cause__).__name__, e)
                else:
                    logger.warning("ValueError: %s", e)

            except GradebookError as e:
                print(f"  ❌ Gradebook error: {e}")
                logger.error("GradebookError: %s", e)

            else:
                print(f"  ✅ '{name.strip().title()}' added with score {score:.1f}")

            finally:
                logger.debug("Add-student attempt completed for name=%r", name)

        elif choice == "v":
            gradebook.display()

        elif choice == "avg":
            try:
                avg = gradebook.get_average()
            except GradebookEmptyError as e:
                print(f"  ❌ {e}")
                logger.warning("Average requested on empty gradebook.")
            else:
                grade = gradebook.get_grade_letter(avg)
                print(f"  📊 Class average: {avg:.2f}  [{grade}]")

        else:
            print("  ❓ Unknown option. Try a, v, avg, or q.")


if __name__ == "__main__":
    run()
