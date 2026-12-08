"""Create the missing parts of the standard agent-context structure.

Existing files are never opened for writing, so running it again is safe.
"""
import argparse
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "assets" / "scaffold"
UI_ROWS = (
    "| User journeys and screens | [App flow](agent-context/app-flow.md) | |\n"
    "| UI, theme, interaction | [Design](agent-context/design.md) | |\n"
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repository", type=Path)
    parser.add_argument("--ui", action="store_true", help="also create the user-journey and design pages")
    parser.add_argument("--dry-run", action="store_true", help="list what would be created")
    args = parser.parse_args(argv)
    root = args.repository.resolve()
    if not root.is_dir():
        parser.exit(2, f"Not a directory: {root}\n")

    created = kept = 0
    for group in ("base", "ui") if args.ui else ("base",):
        for source in sorted((TEMPLATES / group).rglob("*")):
            if source.is_dir():
                continue
            relative = source.relative_to(TEMPLATES / group)
            target = root / relative.with_name(relative.name.removesuffix(".tmpl"))
            label = target.relative_to(root).as_posix()
            if target.exists():
                kept += 1
                print(f"kept     {label}")
                continue
            created += 1
            print(f"created  {label}")
            if args.dry_run:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            text = source.read_text(encoding="utf-8").replace("{{UI_ROWS}}", UI_ROWS if args.ui else "")
            # Mode "x" fails instead of overwriting if the file appeared meanwhile.
            with open(target, "x", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
    print(f"{created} created, {kept} kept{' (dry run)' if args.dry_run else ''}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
