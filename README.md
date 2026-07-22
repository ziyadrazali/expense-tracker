# Expense Tracker

A simple, interactive command-line expense tracker backed by SQLite.
Built to practice clean project structure, testing, and CI — not just to write a script.

![CI](https://github.com/ziyadrazali/expense-tracker/actions/workflows/ci.yml/badge.svg)

## Features

- Add expenses with amount, category, description, and date
- View all expenses or filter by category
- See spending totals per category and overall
- Delete an expense by ID
- Export all expenses to CSV
- Data persisted locally in SQLite (`~/.expense_tracker/expenses.db`)

## Why this project

This is a small project, but it's built the way a real production tool would be:

- **Separation of concerns** — persistence (`db.py`) is fully decoupled from the
  interactive interface (`cli.py`), so either can change independently.
- **Tested** — 17 unit tests covering the data layer and CLI logic, including
  edge cases (invalid input, empty database, missing IDs).
- **CI** — every push runs linting (`ruff`) and the full test suite across
  Python 3.10–3.12 via GitHub Actions.
- **Packaged properly** — installable via `pyproject.toml` with a real console
  entry point (`expense-tracker`), not just "run this script."

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/expense-tracker.git
cd expense-tracker
pip install -e .
```

## Usage

```bash
expense-tracker
```

You'll see an interactive menu:

```
========================================
        EXPENSE TRACKER
========================================
1. Add expense
2. View all expenses
3. View expenses by category
4. Show category totals
5. Delete an expense
6. Export to CSV
7. Exit
----------------------------------------
```

Follow the prompts to add and manage expenses.

## Development

Install with dev dependencies (testing + linting):

```bash
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=expense_tracker --cov-report=term-missing
```

Run the linter:

```bash
ruff check src tests
```

## Project structure

```
expense-tracker/
├── src/expense_tracker/
│   ├── __init__.py
│   ├── db.py       # SQLite persistence layer
│   └── cli.py       # Interactive menu-driven interface
├── tests/
│   ├── test_db.py
│   └── test_cli.py
├── .github/workflows/ci.yml
├── pyproject.toml
└── README.md
```

## Possible extensions

- Monthly/yearly spending trends
- Budget limits with warnings when exceeded
- `argparse`-based non-interactive mode for scripting
- Export to JSON in addition to CSV

## License

MIT — see [LICENSE](LICENSE).
