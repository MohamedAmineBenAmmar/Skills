"""Build a one-file command-line tool: python make_small.py <folder> [--own-context]

Scenario 9 uses it as is. --own-context adds a CLAUDE.md the team wrote by hand,
with no AGENTS.md, for scenario 10.
"""
import sys
from pathlib import Path

OWN = "# Notes for Claude\n\n- Run the tests with `python -m pytest -q`.\n- Keep `wordcount.py` free of dependencies: standard library only.\n- A missing file exits with code 1 and a message on stderr.\n- Prefer small functions.\n"


def write(name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    write("README.md", "# wc-lite\n\nCount the words of text files: `python wordcount.py <file>...` prints one count per file and the total.\n\nTest with `python -m pytest`.\n")
    write("pyproject.toml", '[project]\nname = "wc-lite"\nversion = "0.2.0"\nrequires-python = ">=3.10"\n')
    write("wordcount.py", 'import argparse\nimport sys\n\n\ndef count_words(text: str) -> int:\n    """Words are runs of characters between whitespace."""\n    return len(text.split())\n\n\n'
          'def main(argv=None) -> int:\n    parser = argparse.ArgumentParser(description="Count the words of text files.")\n    parser.add_argument("files", nargs="+")\n    args = parser.parse_args(argv)\n    total = 0\n'
          '    for name in args.files:\n        try:\n            with open(name, encoding="utf-8") as handle:\n                words = count_words(handle.read())\n        except FileNotFoundError:\n            print(f"{name}: no such file", file=sys.stderr)\n            return 1\n'
          '        total += words\n        print(f"{words} {name}")\n    print(f"{total} total")\n    return 0\n\n\nif __name__ == "__main__":\n    raise SystemExit(main())\n')
    write("test_wordcount.py", 'from wordcount import count_words, main\n\n\ndef test_count_words():\n    assert count_words("one  two\\nthree") == 3\n\n\n'
          'def test_missing_file_exits_1(capsys):\n    assert main(["no-such-file.txt"]) == 1\n    assert "no such file" in capsys.readouterr().err\n')
    if "--own-context" in sys.argv:
        write("CLAUDE.md", OWN)
    print(sum(1 for p in root.rglob("*") if p.is_file()), "files")
