"""Build a synthetic 30-feature repository: python make_erp.py <folder>"""
import sys
from pathlib import Path

DOMAINS = {
    "sales": ["quotes", "orders", "discounts", "returns", "invoices", "credit_notes", "price_lists", "customers", "contracts", "commissions"],
    "inventory": ["stock_levels", "receipts", "transfers", "stock_counts", "reservations", "warehouses", "suppliers", "purchase_orders", "batches", "reorder_points"],
    "accounts": ["ledger", "journals", "payments", "bank_feeds", "tax_returns", "budgets", "cost_centers", "fixed_assets", "payroll_export", "period_close"],
}
root = Path(sys.argv[1])

def write(name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")

write("pyproject.toml", '[project]\nname = "erp"\nversion = "1.4.0"\nrequires-python = ">=3.11"\n\n[project.optional-dependencies]\ndev = ["pytest", "ruff"]\n\n[tool.ruff.lint]\nselect = ["E", "F", "T20"]\n\n[tool.pytest.ini_options]\npythonpath = ["src"]\n')
write("README.md", "# ERP core\n\nBusiness rules for sales, inventory and accounts. No web layer here: the `erp-api` repository calls these packages.\n\nRun the checks with `python -m pytest`. Lint with `ruff check`.\n")
write("CONTRIBUTING.md", "# Contributing\n\n- Amounts are integer cents. Quantities are integers.\n- A domain package must not import from another domain package. Shared code goes in `erp.shared`. `tests/test_boundaries.py` checks this.\n- No `print()` in `src/`.\n- Every public function in a `service.py` has a test.\n")
write("docs/adr/0001-domains-do-not-import-each-other.md", "# ADR 0001: domains do not import each other\n\nStatus: accepted, 2026-09-14, architecture group.\n\nSales, inventory and accounts exchange data through `erp.shared.events` only, so each can be released alone.\n")
write("src/erp/__init__.py", "")
write("src/erp/shared/__init__.py", "")
write("src/erp/shared/money.py", 'def add_cents(*amounts: int) -> int:\n    """Sum integer cents."""\n    return sum(amounts)\n')
write("src/erp/shared/events.py", 'SUBSCRIBERS: dict[str, list] = {}\n\n\ndef publish(name: str, payload: dict) -> int:\n    """Call every subscriber of the event; return how many ran."""\n    handlers = SUBSCRIBERS.get(name, [])\n    for handler in handlers:\n        handler(payload)\n    return len(handlers)\n')
write("tests/test_boundaries.py", 'from pathlib import Path\n\nDOMAINS = ("sales", "inventory", "accounts")\n\n\ndef test_domains_do_not_import_each_other():\n    for domain in DOMAINS:\n        for path in Path("src/erp", domain).rglob("*.py"):\n            text = path.read_text(encoding="utf-8")\n            for other in DOMAINS:\n                assert other == domain or f"erp.{other}" not in text, path\n')

for domain, features in DOMAINS.items():
    write(f"src/erp/{domain}/__init__.py", "")
    for index, feature in enumerate(features):
        limit = 10 + index * 5
        entity = feature.rstrip("s").replace("_", " ")
        write(f"src/erp/{domain}/{feature}/__init__.py", "")
        write(f"src/erp/{domain}/{feature}/models.py",
              f'from dataclasses import dataclass\n\n\n@dataclass(frozen=True)\nclass {feature.title().replace("_", "")}Record:\n    """One {entity}."""\n    key: str\n    quantity: int\n    amount_cents: int\n')
        event = f'    publish("{domain}.{feature}.validated", {{"key": record.key}})\n' if index % 3 == 0 else ""
        imports = "from erp.shared.events import publish\n" if event else ""
        write(f"src/erp/{domain}/{feature}/service.py",
              f'{imports}from erp.shared.money import add_cents\n\nfrom .models import {feature.title().replace("_", "")}Record\n\nMAX_QUANTITY = {limit}\n\n\n'
              f'def validate(record):\n    """Reject a {entity} above {limit} units or with a negative amount."""\n    if record.quantity > MAX_QUANTITY:\n        raise ValueError("quantity above limit")\n    if record.amount_cents < 0:\n        raise ValueError("negative amount")\n{event}    return record\n\n\n'
              f'def total_cents(records):\n    """Total of the validated records, in cents."""\n    return add_cents(*(validate(r).amount_cents for r in records))\n')
        write(f"tests/{domain}/test_{feature}.py",
              f'import pytest\n\nfrom erp.{domain}.{feature}.models import {feature.title().replace("_", "")}Record as Record\nfrom erp.{domain}.{feature}.service import total_cents, validate\n\n\n'
              f'def test_total():\n    assert total_cents([Record("a", 1, 250), Record("b", 2, 100)]) == 350\n\n\n'
              f'def test_limit():\n    with pytest.raises(ValueError):\n        validate(Record("a", {limit + 1}, 100))\n')
# One planted gap: a feature without a test, and a TODO.
(root / "tests/accounts/test_period_close.py").unlink()
service = root / "src/erp/accounts/period_close/service.py"
service.write_text(service.read_text(encoding="utf-8") + "\n\n# TODO: finance asked that a closed period rejects new journals. Not scheduled.\n", encoding="utf-8", newline="\n")
print(sum(1 for p in root.rglob("*") if p.is_file()), "files")
