#!/usr/bin/env python3
"""skilllint — проверка SKILL.md перед публикацией или продажей.

Проверяет:
  * frontmatter начинается с --- и закрыт;
  * name есть и совпадает с именем каталога;
  * description ≤ 60 символов, заканчивается точкой;
  * platforms присутствует;
  * тело не пустое, размер ≤ 100 000 символов;
  * нет абсолютных машинных путей (/home/..., /Users/...);
  * related_skills ссылаются на существующие каталоги (если задан --root).

Usage:
  skilllint.py check path/to/skill [--json] [--root repo]
Exit: 0 ok, 1 errors, 2 unreadable.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ABS_PATH = re.compile(r"(/home/[^\s)]+|/Users/[^\s)]+|[A-Z]:\\\\Users\\\\[^\s)]+)")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    problems = []
    if not text.startswith("---"):
        return {}, "", ["frontmatter must start with --- at byte 0"]
    m = re.search(r"\n---\s*\n", text[3:])
    if not m:
        return {}, "", ["frontmatter is not closed with ---"]
    raw = text[3:m.start() + 3]
    body = text[m.end() + 3:]
    try:
        import yaml
        fm = yaml.safe_load(raw) or {}
    except ImportError:
        fm = {}
        for line in raw.splitlines():
            if ":" in line and not line.startswith((" ", "\t")):
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip().strip('"').strip("'")
    except Exception as exc:
        problems.append(f"frontmatter is not valid YAML: {exc}")
        fm = {}
    return fm, body, problems


def check_skill(path: Path, root: Path | None) -> dict:
    skill_dir = path.parent
    problems: list[str] = []
    warnings: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"path": str(path), "errors": [f"unreadable: {exc}"], "warnings": []}

    fm, body, parse_problems = parse_frontmatter(text)
    problems += parse_problems

    name = str(fm.get("name", "")).strip()
    if not name:
        problems.append("missing name")
    elif not NAME_RE.match(name):
        problems.append(f"invalid name: {name!r}")
    elif name != skill_dir.name:
        problems.append(f"name {name!r} does not match directory {skill_dir.name!r}")

    desc = str(fm.get("description", "")).strip()
    if not desc:
        problems.append("missing description")
    else:
        if len(desc) > 60:
            problems.append(f"description is {len(desc)} chars (max 60)")
        if not desc.endswith("."):
            problems.append("description must end with a period")
        for word in ("powerful", "comprehensive", "seamless", "advanced"):
            if word in desc.lower():
                warnings.append(f"marketing word in description: {word}")

    if "platforms" not in fm:
        problems.append("missing platforms")
    if not body.strip():
        problems.append("empty body")
    if len(text) > 100_000:
        problems.append(f"file is {len(text)} chars (max 100000)")

    for i, line in enumerate(text.splitlines(), 1):
        if ABS_PATH.search(line):
            problems.append(f"absolute machine path on line {i}")

    related = fm.get("related_skills") or []
    if root and isinstance(related, list):
        for rel in related:
            if not (root / rel).exists() and not any(root.rglob(f"{rel}/SKILL.md")):
                warnings.append(f"related skill not found in repo: {rel}")

    return {"path": str(path), "name": name, "errors": problems, "warnings": warnings}


def find_skills(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.rglob("SKILL.md"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("path", type=Path)
    c.add_argument("--root", type=Path, default=None)
    c.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if not args.path.exists():
        print(f"error: no such path: {args.path}", file=sys.stderr)
        return 2

    results = [check_skill(p, args.root) for p in find_skills(args.path)]
    if not results:
        print("error: no SKILL.md found", file=sys.stderr)
        return 2

    errors = sum(len(r["errors"]) for r in results)
    warns = sum(len(r["warnings"]) for r in results)
    if args.json:
        print(json.dumps({"skills": results, "errors": errors, "warnings": warns},
                        ensure_ascii=False, indent=2))
    else:
        for r in results:
            status = "OK" if not r["errors"] else "FAIL"
            print(f"{status} {r['path']}")
            for e in r["errors"]:
                print(f"  error: {e}")
            for w in r["warnings"]:
                print(f"  warn: {w}")
        print(f"\nskills: {len(results)}  errors: {errors}  warnings: {warns}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
