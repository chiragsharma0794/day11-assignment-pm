# Day 11 PM — Exception Handling & Logging Assignment

**Date:** 11-03-2026  
**Session:** PM  
**Topics:** try/except/else/finally, custom exceptions, logging, exception chaining, retry logic

## Project Structure

```
day11_pm/
│
├── programs/                        # Part A — Refactored Day 7–10 programs
│   ├── program1_age_calculator.py   # Variables/input — with full exception handling
│   ├── program2_list_stats.py       # Lists — with validation + logging
│   └── program3_dict_gradebook.py   # Dictionaries — with custom exceptions
│
├── data/                            # Sample CSV files for Part B
├── logs/                            # Log files generated at runtime
├── outputs/                         # JSON reports
│
├── file_processor_resilient.py      # Part B — Resilient file processor + retry
├── part_c_answers.py                # Part C — Interview Q&A
├── part_d_ai_task.py                # Part D — @retry decorator with eval
├── error_handling_checklist.md      # Part A documentation
└── README.md
```

## How to Run

```bash
# Part A — Refactored programs
python programs/program1_age_calculator.py
python programs/program2_list_stats.py
python programs/program3_dict_gradebook.py

# Part B — Resilient File Processor
python file_processor_resilient.py

# Part C — Interview Answers
python part_c_answers.py

# Part D — AI Decorator Demo
python part_d_ai_task.py
```
