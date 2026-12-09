"""Seed the session of scenario 7 into a clone of erp-context.bundle: python seed_update_scale.py <folder>

Raises two limits and adds one feature, uncommitted, as a developer's session would.
"""
import sys
from pathlib import Path

SEEDED = (
    "src/erp/sales/quotes/service.py",
    "src/erp/inventory/receipts/service.py",
    "src/erp/accounts/dunning/__init__.py",
    "src/erp/accounts/dunning/service.py",
    "tests/accounts/test_dunning.py",
)


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def replace(root, name, pairs):
    text = (root / name).read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in text, (name, old)
        text = text.replace(old, new)
    write(root, name, text)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    replace(root, SEEDED[0], [("MAX_QUANTITY = 10", "MAX_QUANTITY = 25"), ("above 10 units", "above 25 units")])
    replace(root, SEEDED[1], [("MAX_QUANTITY = 15", "MAX_QUANTITY = 40"), ("above 15 units", "above 40 units")])
    write(root, SEEDED[2], "")
    write(root, SEEDED[3], 'from erp.shared.events import publish\n\nREMINDER_DAYS = (7, 14)\n\n\n'
          'def due_reminders(days_overdue: int) -> list[int]:\n    """The reminder days already reached by an invoice this many days overdue."""\n    return [day for day in REMINDER_DAYS if days_overdue >= day]\n\n\n'
          'def send_reminders(invoice_key: str, days_overdue: int) -> int:\n    """Publish one event per reminder due; return how many were sent."""\n'
          '    due = due_reminders(days_overdue)\n    for day in due:\n        publish("accounts.dunning.reminder", {"key": invoice_key, "day": day})\n    return len(due)\n')
    write(root, SEEDED[4], 'from erp.accounts.dunning.service import due_reminders\n\n\n'
          'def test_reminder_days():\n    assert due_reminders(6) == []\n    assert due_reminders(7) == [7]\n    assert due_reminders(30) == [7, 14]\n')
    print("seeded", len(SEEDED), "files")
