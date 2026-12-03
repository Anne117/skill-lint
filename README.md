# skilllint

[![ci](https://github.com/Anne117/skill-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/Anne117/skill-lint/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Lint `SKILL.md` files before publishing or selling them: frontmatter, limits, paths, links.

```bash
python3 skilllint.py check ~/.hermes/skills/my-skill
python3 skilllint.py check ./skills --root . --json
```

## What it checks

| Check | Level |
|---|---|
| frontmatter starts with `---` and is closed | error |
| `name` present, valid, matches the directory | error |
| `description` ≤ 60 chars and ends with a period | error |
| `platforms` present | error |
| non-empty body, file ≤ 100 000 chars | error |
| absolute machine paths (`/home/...`, `/Users/...`) | error |
| marketing words in the description | warning |
| `related_skills` missing from the repo | warning |

Exit: `0` clean, `1` errors, `2` unreadable path.

## Why

Skills are installed and sold by other people. A cheap check before publishing catches
what breaks installation later: a name that does not match the folder, a description that
gets truncated, a home directory path baked into the text.

## Tests

```bash
python -m pytest tests -q
```

A good skill passes; a bad one produces five errors (name, length, period, platforms, path).

## Limitations

- Checks structure, not the quality of the content.
- YAML parsing uses PyYAML when available, otherwise a minimal fallback.
- Does not audit scripts inside the skill — use `secrets-hygiene` for that.

## Кратко по-русски

Проверка скиллов перед публикацией: имя совпадает с папкой, описание не длиннее 60 символов
и с точкой, указаны платформы, нет домашних путей, ссылки на другие скиллы существуют.

## License

MIT © 2026 Anne (Anne117)
