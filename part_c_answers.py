"""
Part C — Interview Ready
=========================
Q1: Complete execution flow of try/except/else/finally
Q2: safe_json_load(filepath)
Q3: Fix 3 bugs in process_data()
"""

import json
import logging
from pathlib import Path

# ── Logging setup ──────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[logging.FileHandler("logs/part_c.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# Q1 — Conceptual: Execution flow of try / except / else / finally
# ══════════════════════════════════════════════════════════════════════════════
"""
ANSWER — Q1
───────────

Block-by-block execution rules:

  try        : Always executes first. If an exception is raised inside,
               Python immediately jumps to the matching except block.

  except     : Runs ONLY when the try block raises a matching exception.
               Multiple except clauses are checked top-to-bottom; first match wins.
               Does NOT run if try completes without error.

  else       : Runs ONLY when the try block completed WITHOUT raising any exception.
               Useful for code that should only run on success, keeping it
               visually separate from the "happy path" in try.

  finally    : ALWAYS runs — whether an exception occurred or not, whether
               a return/break/continue was hit, or even if the except block
               itself raised an exception. Used for cleanup (close files, release
               locks, etc.).

─────────────────────────────────────────────────────────────────────────────
What if an exception occurs inside the else block?
  The else block is NOT protected by the try/except above it.
  If else raises an exception, it propagates upward like any normal exception —
  it is NOT caught by the except clauses of the same try statement.
  To handle it, you would need an outer try/except.

─────────────────────────────────────────────────────────────────────────────
Code example using all four blocks together:
"""

def divide(a: float, b: float) -> float | None:
    """Demonstrates all four blocks: try, except, else, finally."""
    result = None
    print(f"\n  Attempting {a} ÷ {b} …")

    try:
        # try: attempt the risky operation
        result = a / b

    except ZeroDivisionError:
        # except: runs ONLY when ZeroDivisionError was raised
        print("  except → Cannot divide by zero!")
        logger.warning("ZeroDivisionError: %s / %s", a, b)

    except TypeError as e:
        # except: different exception type
        print(f"  except → Type error: {e}")
        logger.warning("TypeError in divide: %s", e)

    else:
        # else: runs ONLY when try completed without ANY exception
        print(f"  else   → Result = {result:.4f}  (no exception occurred)")

    finally:
        # finally: ALWAYS runs — even after return, break, or exception
        print(f"  finally → Cleanup done. result={result}")

    return result


# ══════════════════════════════════════════════════════════════════════════════
# Q2 — Coding: safe_json_load(filepath)
# ══════════════════════════════════════════════════════════════════════════════

def safe_json_load(filepath: str | Path) -> dict | None:
    """
    Safely read and parse a JSON file.

    Handles:
      FileNotFoundError  — file does not exist at given path
      json.JSONDecodeError — file exists but content is not valid JSON
      PermissionError    — OS denies read access to the file

    Returns:
      dict   — parsed JSON content on success
      None   — on any failure (error is logged, not raised)

    Logging:
      ERROR level for all failures, with the filepath and reason.
    """
    path = Path(filepath)

    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

    except FileNotFoundError:
        logger.error("safe_json_load: file not found — '%s'", path)
        return None

    except json.JSONDecodeError as e:
        logger.error(
            "safe_json_load: invalid JSON in '%s' — line %d col %d: %s",
            path, e.lineno, e.colno, e.msg,
        )
        return None

    except PermissionError:
        logger.error("safe_json_load: permission denied reading '%s'", path)
        return None

    else:
        logger.info("safe_json_load: successfully loaded '%s'", path)
        return data


# ══════════════════════════════════════════════════════════════════════════════
# Q3 — Debug & Fix: process_data()
# ══════════════════════════════════════════════════════════════════════════════
"""
ORIGINAL BUGGY CODE (3 bugs):

    def process_data(data_list):
        results = []
        for item in data_list:
            try:
                value = int(item)
                results.append(value * 2)
            except:                          # BUG 1: bare except
                print("Error occurred")      # BUG 3: uninformative message
                continue
            finally:
                return results               # BUG 2: return in finally exits on iteration 1
        return results

─────────────────────────────────────────────────────────────────────────────
BUG EXPLANATIONS:

BUG 1 — Bare except:
  `except:` catches EVERYTHING, including KeyboardInterrupt (Ctrl+C) and
  SystemExit. This prevents the program from being interrupted or stopped
  gracefully. It also hides programming errors like NameError or AttributeError
  that you should actually see and fix.
  Fix: `except (ValueError, TypeError) as e` — catch only what you expect.

BUG 2 — return inside finally:
  `finally` always executes — even when `continue` is hit. So on the very
  FIRST iteration (whether it succeeds or fails), `return results` runs and
  exits the function immediately. The loop only ever processes one item.
  Fix: Remove `return` from finally. Use finally only for side effects
  (logging, cleanup), never for control flow that exits the function.

BUG 3 — Uninformative error message:
  `print("Error occurred")` gives the developer no useful information.
  The user/developer can't tell which item failed or why.
  Fix: include the item and the exception: `f"Skipping {item!r}: {e}"`
"""

def process_data(data_list: list) -> list[int]:
    """
    Convert each item in data_list to int, double it, collect results.
    Skips items that cannot be converted; logs the reason.

    Fixed:
      1. Specific except (ValueError, TypeError) instead of bare except
      2. return moved outside finally — finally only logs
      3. Error message includes item value and exception detail
    """
    results: list[int] = []

    for item in data_list:
        try:
            value = int(item)
            results.append(value * 2)

        except (ValueError, TypeError) as e:
            # FIX 1: specific exceptions only
            # FIX 3: informative message with item and reason
            print(f"  Skipping {item!r}: {type(e).__name__} — {e}")
            logger.warning("process_data skipped item=%r: %s", item, e)
            continue

        finally:
            # FIX 2: finally only logs — NO return here
            logger.debug("process_data iteration complete, item=%r", item)

    return results   # return is OUTSIDE the loop and outside finally


# ══════════════════════════════════════════════════════════════════════════════
# Demo / self-test
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    print("=" * 60)
    print("Q1 — try/except/else/finally execution demo")
    print("=" * 60)
    divide(10, 3)      # → else runs
    divide(10, 0)      # → except ZeroDivisionError runs
    divide(10, "x")    # → except TypeError runs

    print()
    print("=" * 60)
    print("Q2 — safe_json_load demo")
    print("=" * 60)

    # Test 1: valid JSON
    valid_path = Path("outputs/processing_report.json")
    if valid_path.exists():
        result = safe_json_load(valid_path)
        print(f"  Valid file loaded: {result is not None} — keys: {list(result.keys()) if result else 'N/A'}")

    # Test 2: file not found
    result = safe_json_load("nonexistent.json")
    print(f"  Missing file     : returned {result}")

    # Test 3: invalid JSON
    bad_path = Path("logs/_bad_test.json")
    bad_path.write_text("{ this is not valid json !!!", encoding="utf-8")
    result = safe_json_load(bad_path)
    print(f"  Bad JSON file    : returned {result}")
    bad_path.unlink()

    print()
    print("=" * 60)
    print("Q3 — process_data (fixed) demo")
    print("=" * 60)
    data = ["10", "20", "abc", "30", None, "40", "3.9"]
    results = process_data(data)
    print(f"\n  Input  : {data}")
    print(f"  Output : {results}")


if __name__ == "__main__":
    main()
