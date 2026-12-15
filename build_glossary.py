"""Regenerate the Glossary section of README.md from CONTEXT.md."""

import re
from pathlib import Path

START = "<!-- glossary:start -->"
END = "<!-- glossary:end -->"


def render(context):
    language = context.split("## Language", 1)[1]
    out = ["## Glossary"]
    lines = language.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        group = re.fullmatch(r"### (.+)", line)
        term = re.fullmatch(r"\*\*(.+)\*\*:", line)
        if group:
            out += ["", line, ""]
        elif term:
            body = []
            i += 1
            while i < len(lines) and lines[i].strip():
                if not lines[i].startswith("_Avoid_:"):
                    body.append(lines[i].strip())
                i += 1
            out.append(f"- **{term[1]}**: {' '.join(body)}")
            continue
        i += 1
    return "\n".join(out)


def splice(page, fragment):
    if START not in page or END not in page:
        raise ValueError("glossary markers not found")
    before = page.split(START, 1)[0]
    after = page.split(END, 1)[1]
    return f"{before}{START}\n{fragment}\n{END}{after}"


if __name__ == "__main__":
    root = Path(__file__).parent
    page = root / "README.md"
    fragment = render((root / "CONTEXT.md").read_text())
    page.write_text(splice(page.read_text(), fragment))
