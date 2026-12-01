# Contributing

Read this before you write any code.

## Rules

1. **Edit only your own files.** That means your `src/` file(s) and the matching `tests/test_*.py`. See the owners table in [README.md](README.md). If you need a change in someone else's file, ask them.
2. **Don't change function signatures.** Names, parameters, return types and the report format in `loader.py` are a contract. Other people's code depends on them. If you think one has to change, raise it with the team first. Wabi (integration) makes the final call.
3. **Work on your own branch.** Name it after you and your part, for example `kidus-graph` or `milki-bfs`.
4. **Never push to `main`.** All changes go through a pull request.
5. **Open a PR when your module is ready.** Its tests must pass, and you need at least one review before it's merged.

## Workflow

```bash
git checkout main
git pull
git checkout -b yourname-part
# ... write code + tests ...
python -m unittest discover -s tests -t .
git add src/yourfile.py tests/test_yourfile.py   # only your own files, never "git add ."
git commit -m "Implement <module>"
git push -u origin yourname-part
# then open a Pull Request into main
```

## Code expectations

- Standard library only. No `collections.deque` in the queue, and no `sorted()` or `.sort()` in `merge_sort.py`.
- Keep the docstrings. Update the Time line if your complexity is different.
- Replace the single example test with real tests, and cover every TODO edge case in your test file.
- Update your row in [PROGRESS.md](PROGRESS.md) when you open your PR.
