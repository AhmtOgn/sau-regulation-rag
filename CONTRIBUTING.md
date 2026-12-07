# Contributing

## Workflow

1. Every task starts with a GitHub issue.
2. Create a branch from `main` for the issue, including the issue number:
   - `feature/<issue>-short-name` for code, e.g. `feature/2-docling-convert`
   - `docs/<issue>-short-name` for documentation, e.g. `docs/1-project-setup`
   - `fix/<issue>-short-name` for bug fixes
3. Do not push directly to `main`. Open a pull request.
4. Write `Closes #N` in the PR description to close the related issue on merge
   (use `Refs #N` if the issue is not fully done).
5. The other team member reviews the PR before it is merged.

## Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org):

```
<type>: <short description in imperative mood> (#<issue>)
```

| Type       | When to use                                  |
|------------|----------------------------------------------|
| `feat`     | New functionality                            |
| `fix`      | Bug fix                                      |
| `docs`     | Documentation only (README, comments)        |
| `refactor` | Code change that neither fixes nor adds      |
| `chore`    | Setup, dependencies, config, .gitignore      |
| `test`     | Adding or updating tests / evaluation        |

Examples:
- ✅ `feat: add Docling PDF to Markdown conversion (#2)`
- ✅ `docs: add README and contributing guidelines (#1)`
- ✅ `chore: ignore chroma_db directory (#1)`
- ❌ `added stuff`, `fixes`, `update`

## Shared Settings

Shared values (collection name, embedding model, database path) are defined only in
`src/config.py`. Change them there, never hard-code them in other files.

## Generated Files

Do not commit `.venv/` or `chroma_db/`. They are created locally.