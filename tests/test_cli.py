"""Tests for expense_tracker.cli, focused on logic that doesn't need a
live terminal (input() is monkeypatched)."""

import builtins

import pytest

from expense_tracker import cli
from expense_tracker.db import ExpenseDB


@pytest.fixture
def db():
    database = ExpenseDB(db_path=":memory:")
    yield database
    database.close()


def _fake_input(monkeypatch, responses):
    """Feed a queue of canned responses to builtins.input()."""
    responses_iter = iter(responses)
    monkeypatch.setattr(builtins, "input", lambda *_args: next(responses_iter))


def test_prompt_float_rejects_non_numeric_then_accepts(monkeypatch, capsys):
    _fake_input(monkeypatch, ["abc", "-5", "12.5"])
    result = cli.prompt_float("Amount: ")
    assert result == 12.5
    out = capsys.readouterr().out
    assert "valid number" in out
    assert "greater than 0" in out


def test_prompt_nonempty_rejects_blank_then_accepts(monkeypatch):
    _fake_input(monkeypatch, ["", "   ", "food"])
    assert cli.prompt_nonempty("Category: ") == "food"


def test_add_expense_flow_inserts_row(monkeypatch, db):
    _fake_input(monkeypatch, ["42", "food", "groceries", ""])
    cli.add_expense_flow(db)
    expenses = db.list_expenses()
    assert len(expenses) == 1
    assert expenses[0].amount == 42
    assert expenses[0].category == "food"
    assert expenses[0].description == "groceries"


def test_delete_flow_removes_expense(monkeypatch, db):
    expense_id = db.add_expense(10, "food")
    _fake_input(monkeypatch, [str(expense_id)])
    cli.delete_flow(db)
    assert db.list_expenses() == []


def test_delete_flow_cancel_on_blank(monkeypatch, db):
    db.add_expense(10, "food")
    _fake_input(monkeypatch, [""])
    cli.delete_flow(db)
    assert len(db.list_expenses()) == 1


def test_export_csv_flow_writes_file(monkeypatch, db, tmp_path):
    db.add_expense(15, "food", "snacks")
    out_file = tmp_path / "out.csv"
    _fake_input(monkeypatch, [str(out_file)])
    cli.export_csv_flow(db)
    content = out_file.read_text()
    assert "food" in content
    assert "snacks" in content
