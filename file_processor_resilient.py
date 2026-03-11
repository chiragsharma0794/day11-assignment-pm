"""
Part B — Resilient File Processor with Retry Logic
====================================================
Reads a directory of CSV files, handles corrupted/empty/wrong-format files
gracefully, retries on PermissionError, and exports a processing_report.json.

Self-study topics used:
  time.sleep()       — pause between retries
  traceback module   — format full exception tracebacks for logs
  Graceful degradation — skip bad files, keep processing the rest
"""

import csv
import json
import logging
import time
import traceback
from datetime import datetime
from pathlib import Path


# ── Logging setup ──────────────────────────────────────────────────────────────
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/file_processor.log", encoding="utf-8"),
        logging.StreamHandler(),   # also print to console for visibility
    ],
)
logger = logging.getLogger("file_processor")


# ── Custom Exceptions ──────────────────────────────────────────────────────────
class EmptyFileError(ValueError):
    """Raised when a CSV file has no content at all."""
    def __init__(self, path: Path) -> None:
        super().__init__(f"File '{path.name}' is empty.")


class MissingColumnsError(ValueError):
    """Raised when a CSV is missing required columns."""
    def __init__(self, path: Path, missing: list[str]) -> None:
        self.missing = missing
        super().__init__(
            f"File '{path.name}' is missing required columns: {missing}"
        )


class DataParseError(ValueError):
    """Raised when a data row cannot be parsed into expected types."""
    def __init__(self, path: Path, row: dict, reason: str) -> None:
        self.row = row
        super().__init__(
            f"File '{path.name}' has unparseable row {dict(row)}: {reason}"
        )


# ── Required columns ──────────────────────────────────────────────────────────
REQUIRED_COLUMNS = {"date", "product", "qty", "price"}


# ── File reader with retry on PermissionError ──────────────────────────────────
def read_csv_with_retry(
    filepath: Path, max_retries: int = 3, delay: float = 1.0
) -> list[dict]:
    """
    Attempt to open and read a CSV file. Retries up to max_retries times
    if a PermissionError is encountered, waiting delay seconds between tries.

    Returns a list of validated row dicts.
    Raises the specific exception that caused failure on final attempt.
    """
    last_exception: Exception | None = None

    for attempt in range(1, max_retries + 1):
        try:
            return _parse_csv(filepath)

        except PermissionError as e:
            last_exception = e
            logger.warning(
                "PermissionError on '%s' (attempt %d/%d). Retrying in %.0fs…",
                filepath.name, attempt, max_retries, delay,
            )
            if attempt < max_retries:
                time.sleep(delay)   # time.sleep() pauses between retries

        except (EmptyFileError, MissingColumnsError, DataParseError):
            raise   # Non-retryable — bubble up immediately

        except Exception:
            raise   # Unknown errors also non-retryable

    # All retries exhausted
    raise last_exception  # type: ignore[misc]


def _parse_csv(filepath: Path) -> list[dict]:
    """
    Internal parser — validates structure and parses each row.
    Raises specific exceptions for each failure mode.
    """
    if filepath.stat().st_size == 0:
        raise EmptyFileError(filepath)

    rows: list[dict] = []

    with filepath.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)

        # Validate columns
        if reader.fieldnames is None:
            raise EmptyFileError(filepath)

        actual = {col.strip() for col in reader.fieldnames}
        missing = list(REQUIRED_COLUMNS - actual)
        if missing:
            raise MissingColumnsError(filepath, missing)

        for raw_row in reader:
            row = {k.strip(): v.strip() for k, v in raw_row.items()}

            # Validate qty and price are numeric
            try:
                qty = int(row["qty"])
                price = float(row["price"])
            except (ValueError, KeyError) as e:
                raise DataParseError(filepath, row, str(e)) from e

            rows.append({
                "date": row["date"],
                "product": row["product"],
                "qty": qty,
                "price": price,
                "revenue": round(qty * price, 2),
            })

    if not rows:
        raise EmptyFileError(filepath)

    return rows


# ── Aggregate calculations ─────────────────────────────────────────────────────
def calculate_aggregates(rows: list[dict]) -> dict:
    """Compute per-product and overall totals from a list of validated rows."""
    revenue_by_product: dict[str, float] = {}

    for row in rows:
        product = row["product"]
        revenue_by_product[product] = (
            revenue_by_product.get(product, 0.0) + row["revenue"]
        )

    return {
        "total_rows": len(rows),
        "total_revenue": round(sum(revenue_by_product.values()), 2),
        "revenue_by_product": {k: round(v, 2) for k, v in sorted(revenue_by_product.items())},
    }


# ── Main processor ─────────────────────────────────────────────────────────────
def process_directory(data_dir: Path, output_dir: Path) -> None:
    """
    Process all CSV files in data_dir.
    Gracefully degrades — logs and skips failures, continues with valid files.
    Exports processing_report.json to output_dir.
    """
    output_dir.mkdir(exist_ok=True)
    csv_files = sorted(data_dir.glob("*.csv"))

    if not csv_files:
        logger.warning("No CSV files found in '%s'.", data_dir)
        return

    logger.info("Starting processing run: %d file(s) found.", len(csv_files))

    files_processed: list[dict] = []
    files_failed: list[dict] = []
    all_rows: list[dict] = []

    for filepath in csv_files:
        logger.info("Processing: %s", filepath.name)

        try:
            rows = read_csv_with_retry(filepath)
            aggregates = calculate_aggregates(rows)
            all_rows.extend(rows)

            files_processed.append({
                "filename": filepath.name,
                "rows_read": aggregates["total_rows"],
                "total_revenue": aggregates["total_revenue"],
                "revenue_by_product": aggregates["revenue_by_product"],
            })
            logger.info(
                "✔ %s — %d rows, revenue=%.2f",
                filepath.name, aggregates["total_rows"], aggregates["total_revenue"],
            )

        except Exception as e:
            # traceback.format_exc() captures the full stack trace as a string
            tb = traceback.format_exc()
            logger.error("✘ Failed to process '%s': %s", filepath.name, e)
            logger.debug("Traceback for '%s':\n%s", filepath.name, tb)

            files_failed.append({
                "filename": filepath.name,
                "error_type": type(e).__name__,
                "error_message": str(e),
                "traceback": tb.strip(),
            })
            # Graceful degradation: log, record failure, and continue
            continue

    # ── Build & write report ───────────────────────────────────────────────────
    overall = calculate_aggregates(all_rows) if all_rows else {
        "total_rows": 0, "total_revenue": 0.0, "revenue_by_product": {}
    }

    report = {
        "metadata": {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "data_directory": str(data_dir),
            "files_found": len(csv_files),
            "files_processed": len(files_processed),
            "files_failed": len(files_failed),
        },
        "overall_summary": {
            "total_rows": overall["total_rows"],
            "total_revenue": overall["total_revenue"],
            "revenue_by_product": overall["revenue_by_product"],
        },
        "successful_files": files_processed,
        "error_details": files_failed,
    }

    report_path = output_dir / "processing_report.json"
    with report_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    logger.info(
        "Report written → %s  (%d processed, %d failed)",
        report_path, len(files_processed), len(files_failed),
    )

    # Print summary to console
    print("\n" + "=" * 55)
    print("  Processing Summary")
    print("=" * 55)
    print(f"  Files found    : {len(csv_files)}")
    print(f"  Processed ✔    : {len(files_processed)}")
    print(f"  Failed    ✘    : {len(files_failed)}")
    print(f"  Total revenue  : ₹{overall['total_revenue']:,.2f}")
    print(f"  Report saved   : {report_path}")
    print("=" * 55)


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    process_directory(
        data_dir=Path("data"),
        output_dir=Path("outputs"),
    )
