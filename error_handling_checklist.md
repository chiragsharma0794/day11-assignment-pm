# Error Handling Checklist — Day 11 PM

This document describes the exception handling strategy applied to all three
refactored programs in Part A.

---

## Program 1 — Age Calculator (`program1_age_calculator.py`)

| # | Exception Caught | Recovery Action | User Sees | Logged |
|---|-----------------|-----------------|-----------|--------|
| 1 | `ValueError` (from `int()`) | Loop continues, re-prompts | `"'abc' is not a valid age."` | `WARNING` with raw input |
| 2 | `AgeValidationError` (custom, subclass of `ValueError`) | Loop continues, re-prompts | `"Age must be between 0 and 150, got -5"` | `WARNING` with age value |
| 3 | `Exception` (catch-all safety net) | Loop continues | `"An unexpected error occurred."` | `ERROR` with full traceback |

**`else` block:** Runs only on valid input — prints all stats and breaks the loop.  
**`finally` block:** Always logs `"Attempt N completed"` — even after `break`.

---

## Program 2 — List Statistics (`program2_list_stats.py`)

| # | Exception Caught | Recovery Action | User Sees | Logged |
|---|-----------------|-----------------|-----------|--------|
| 1 | `EmptyListError` (custom) | Re-prompts | `"Cannot compute statistics on an empty list."` | `WARNING` |
| 2 | `ListParseError` (custom) | Re-prompts | Lists the bad tokens found | `WARNING` with `bad_tokens` list |
| 3 | `StatisticsError` (from `statistics.stdev`) | Sets `std_dev = "N/A"` and continues | Shown in output table as `"N/A"` | Not logged (non-critical) |
| 4 | `Exception` (safety net) | Re-prompts | `"Unexpected error."` | `ERROR` with traceback |

**`else` block:** Runs stats display only when parsing and computation succeed.  
**`finally` block:** Always logs the raw input string for audit purposes.

---

## Program 3 — Student Gradebook (`program3_dict_gradebook.py`)

| # | Exception Caught | Recovery Action | User Sees | Logged |
|---|-----------------|-----------------|-----------|--------|
| 1 | `DuplicateStudentError` (custom) | Re-prompts | `"Student 'Alice' already exists."` | `WARNING` |
| 2 | `InvalidScoreError` (custom) | Re-prompts | `"Score must be between 0 and 100, got 110."` | `WARNING` |
| 3 | `ValueError` (non-numeric input or empty name) | Re-prompts | `"'abc' is not a valid number."` | `WARNING`, includes chained exception type |
| 4 | `GradebookEmptyError` (custom) | Re-prompts | `"Gradebook is empty. Add students first."` | `WARNING` |
| 5 | `GradebookError` (base class catch) | Re-prompts | `"Gradebook error: ..."` | `ERROR` |

**Exception chaining used:** `raise ValueError(...) from e` in `get_score_input()` —
preserves the original `ValueError` from `float()` as `__cause__`, useful for debugging.

**`else` block:** Confirms successful add only when no exception raised.  
**`finally` block:** Logs every add-student attempt regardless of outcome.

---

## Custom Exception Hierarchy

```
Exception
└── GradebookError                  (base for all gradebook errors)
    ├── DuplicateStudentError
    ├── InvalidScoreError
    └── GradebookEmptyError

ValueError
├── AgeValidationError              (program 1)
├── EmptyListError                  (program 2)
└── ListParseError                  (program 2)
```

### Why subclass built-in exceptions?
- `AgeValidationError(ValueError)` — callers can catch `ValueError` broadly OR
  `AgeValidationError` specifically, depending on how much detail they need.
- `GradebookError(Exception)` — creates a namespace so callers can catch all
  gradebook-related errors with a single `except GradebookError` clause.

---

## Logging Levels Used

| Level | When used |
|-------|-----------|
| `DEBUG` | Every attempt / input received (high-frequency, dev-only) |
| `INFO` | Successful operations (student added, session ended) |
| `WARNING` | Expected user errors (bad input, duplicates, out-of-range) |
| `ERROR` | Unexpected exceptions — includes `exc_info=True` for traceback |

**Key design choice:** `WARNING` and above go to the log file only. Users see
friendly `print()` messages. This separates the *developer view* from the
*user view* — a standard production pattern.
