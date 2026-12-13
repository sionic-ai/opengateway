#!/usr/bin/env python3
"""Validate skill metadata, local Markdown links, and plugin manifests."""

import argparse
import json
import re
from pathlib import Path
from textwrap import dedent
from typing import Iterator
from urllib.parse import unquote, urlsplit


NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FIELD = re.compile(r"^(name|description):[ \t]*(.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
DESTINATION = r"(?:<(?P<angle>[^<>\n]+)>|(?P<bare>(?:\\[^\n]|[^\s()<>\\]|\([^\s()]*\))+))"
TITLE = r'''(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\))'''
INLINE_LINK = re.compile(
    r"(?<!\\)\[(?:\\[^\n]|[^\[\]\\]|\[[^\[\]]*\])*\]\(\s*"
    + DESTINATION + rf"(?:\s+{TITLE})?\s*\)"
)
REFERENCE_LINK = re.compile(r"^ {0,3}\[[^\[\]]+\]:[ \t\n]*" + DESTINATION, re.MULTILINE)
CODE_SPAN = re.compile(r"(?<![\\`])(`+)(?!`).+?(?<!`)\1(?!`)", re.DOTALL)
COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
ESCAPE = re.compile(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\]\\^_`{|}~])")
BLANK = re.compile(r"[^\n]")
Problem = tuple[int, str]


def frontmatter_end(lines: list[str]) -> int:
    if lines and lines[0] == "---":
        return next((i for i, line in enumerate(lines[1:], 1) if line in ("---", "...")), 0)
    return 0


def validate_frontmatter(path: Path, lines: list[str], end: int) -> Iterator[Problem]:
    if not end:
        yield 1, "missing or unclosed YAML frontmatter"
        return

    fields: dict[str, tuple[int, str]] = {}
    for i in range(1, end):
        match = FIELD.fullmatch(lines[i])
        if not match:
            continue
        key, value = match.groups()
        number = i + 1
        if key in fields:
            yield number, f"duplicate {key}"
            continue
        value = value.strip()
        if re.fullmatch(r"[|>][-+]?", value):
            block = []
            for line in lines[i + 1:end]:
                if line and not line[0].isspace():
                    break
                block.append(line)
            content = dedent("\n".join(block)).strip()
            value = re.sub(r"(?<=\S)\n(?=\S)", " ", content) if value[0] == ">" else content
        elif value.startswith(("'", '"')):
            if len(value) < 2 or value[-1] != value[0]:
                yield number, f"unterminated quoted {key}"
                continue
            if value[0] == "'":
                value = value[1:-1].replace("''", "'")
            else:
                try:
                    value = json.loads(value)
                except json.JSONDecodeError:
                    yield number, f"invalid quoted {key}"
                    continue
        else:
            value = re.split(r"(?:^|[ \t]+)#", value, maxsplit=1)[0].rstrip()
        fields[key] = number, value

    if "name" not in fields:
        yield 1, "missing name"
    else:
        number, name = fields["name"]
        if len(name) > 64 or not NAME.fullmatch(name):
            yield number, "name must be at most 64 lowercase letters, digits, and single hyphens"
        if name != path.parent.name:
            yield number, f"name must match directory '{path.parent.name}'"

    if "description" not in fields:
        yield 1, "missing description"
    else:
        number, description = fields["description"]
        if not description.strip() or len(description) > 1024:
            yield number, "description must be 1..1024 characters"


def markdown_body(lines: list[str], end: int) -> str:
    """Mask code and comments, retaining newlines for diagnostics."""
    fence = ""
    body = []
    for i, line in enumerate(lines):
        if end and i <= end:
            body.append("")
            continue
        match = FENCE.fullmatch(line)
        if fence:
            body.append("")
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = ""
        elif match and (match[1][0] == "~" or "`" not in match[2]):
            fence = match[1]
            body.append("")
        else:
            body.append(line)
    return re.sub(
        f"(?:{COMMENT.pattern})|(?:{CODE_SPAN.pattern})",
        lambda match: BLANK.sub(" ", match[0]),
        "\n".join(body),
        flags=re.DOTALL,
    )


def validate_links(path: Path, text: str) -> Iterator[Problem]:
    matches = sorted(
        [*INLINE_LINK.finditer(text), *REFERENCE_LINK.finditer(text)],
        key=lambda match: match.start(),
    )
    for match in matches:
        target = ESCAPE.sub(r"\1", match["angle"] or match["bare"])
        if target.startswith(("#", "/")):
            continue
        url = urlsplit(target)
        if url.scheme or not url.path:
            continue
        relative = unquote(url.path)
        if not relative.endswith("/") and (path.parent / relative).is_file():
            continue
        yield text.count("\n", 0, match.start()) + 1, f"broken relative link '{target}'"


def validate_json(path: Path) -> Iterator[Problem]:
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        yield exc.lineno, f"invalid JSON: {exc.msg}"
    except (OSError, UnicodeError) as exc:
        yield 1, f"cannot read JSON: {exc}"


def validate_markdown(path: Path, is_skill: bool) -> Iterator[Problem]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        yield 1, f"cannot read Markdown: {exc}"
        return
    end = frontmatter_end(lines)
    if is_skill:
        yield from validate_frontmatter(path, lines, end)
    yield from validate_links(path, markdown_body(lines, end))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    root = parser.parse_args().root
    skills = set(root.glob("skills/*/SKILL.md"))
    docs = sorted({root / "README.md", root / "CONTRIBUTING.md", *root.glob("skills/**/*.md")})
    manifests = sorted([*root.glob(".claude-plugin/*.json"), *root.glob(".cursor-plugin/*.json")])
    problems = 0
    for path in docs + manifests:
        issues = validate_json(path) if path.suffix == ".json" else validate_markdown(path, path in skills)
        for line, message in issues:
            print(f"{path.relative_to(root).as_posix()}:{line}: {message}")
            problems += 1
    print(f"Checked {len(skills)} skill(s), {len(docs)} Markdown file(s), and "
          f"{len(manifests)} JSON manifest(s): {problems} problem(s).")
    return int(problems != 0)


if __name__ == "__main__":
    raise SystemExit(main())
