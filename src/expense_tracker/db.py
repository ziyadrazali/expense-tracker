"""SQLite persistence layer for the expense tracker.

All database access is isolated here so the CLI stays thin and this
module can be unit tested independently (e.g. against an in-memory DB).
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DEFAULT_DB_PATH = Path.home() / ".expense_tracker" / "expenses.db"


@dataclass
class Expense:
    """A single expense record."""

    id: int | None
    date: str          # ISO format YYYY-MM-DD
    category: str
    amount: float
    description: str


class ExpenseDB:
    """Thin wrapper around a SQLite connection for expense records."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT
            )
            """
        )
        self.conn.commit()

    def add_expense(
        self,
        amount: float,
        category: str,
        description: str = "",
        expense_date: str | None = None,
    ) -> int:
        """Insert a new expense and return its id."""
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        expense_date = expense_date or date.today().isoformat()
        cursor = self.conn.execute(
            "INSERT INTO expenses (date, category, amount, description) "
            "VALUES (?, ?, ?, ?)",
            (expense_date, category, amount, description),
        )
        self.conn.commit()
        return cursor.lastrowid

    def list_expenses(self, category: str | None = None) -> list[Expense]:
        """Return all expenses, optionally filtered by category."""
        if category:
            rows = self.conn.execute(
                "SELECT * FROM expenses WHERE category = ? ORDER BY date DESC",
                (category,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM expenses ORDER BY date DESC"
            ).fetchall()
        return [Expense(**dict(row)) for row in rows]

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by id. Returns True if a row was deleted."""
        cursor = self.conn.execute(
            "DELETE FROM expenses WHERE id = ?", (expense_id,)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def total_by_category(self) -> dict[str, float]:
        """Return {category: total_amount} across all expenses."""
        rows = self.conn.execute(
            "SELECT category, SUM(amount) as total FROM expenses "
            "GROUP BY category ORDER BY total DESC"
        ).fetchall()
        return {row["category"]: row["total"] for row in rows}

    def total_amount(self) -> float:
        """Return the sum of all expenses."""
        row = self.conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM expenses"
        ).fetchone()
        return row["total"]

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "ExpenseDB":
        return self

    def __exit__(self, *_exc_info) -> None:
        self.close()
