# Phase 2 Progress Report

All 9 PRs are merged into `main`. Tagged as `phase-2`.

## Completed features

| Component | Owner | Status | Time complexity | Space complexity |
|---|---|---|---|---|
| Graph (adjacency list) | Kidus | Merged | O(1) average per insertion | O(V + E) total |
| CSV loader + data cleaning | Rebira | Merged | O(n + m) average | O(n + m) |
| Custom queue + BFS (depth 2) | Milki | Merged | O(V + E) worst case | O(V) |
| Mutual-friend counting | Mariamawit | Merged | O(C * d²) worst case | O(C * d) |
| Merge sort (ranking) | Melat | Merged | O(n log n) | O(n) |
| Trie (name prefix search) | Sabah | Merged |  O(P + K + R²) |  O(R + Lmax) |
| Integration tests + CLI demo | Sara | Merged | O(V + E + C * d² + C log C) | O(V + E + C * d) |
| Repo, merging, report | Wabi | Done | — | — |

## Test results

Command: `python -m unittest discover -s tests -t . -v`

**90 tests run, 90 passed, 0 failed.**

| File | Tests | Edge cases covered |
|---|---|---|
| test_graph.py | 16 | empty graph, duplicate user/edge ignored, self-loop rejected, unknown user rejected, undirected edges, isolated user, removing missing edge/unknown user, `friends_of` returns a copy |
| test_loader.py | 25 | empty file, header-only, blank lines (line numbers still correct), Excel BOM, quoted name with comma, blank/whitespace name, non-integer IDs, wrong column count, duplicate ID keeps first, duplicate and reversed-duplicate friendships, self-links, unknown users, friendships to dropped users, dirty data gives same pairs as clean |
| test_queue.py | 11 | dequeue on empty raises `IndexError`, FIFO with interleaved ops, reuse after emptying, `None` item, 100,000 items stays fast, no `collections.deque` |
| test_bfs.py | 15 | user with no friends, unknown user, cycles terminate, candidate reached by two paths counted once, depth-3 users excluded, direct friends never candidates, disconnected component, graph not modified, uses custom queue |
| test_mutual.py | 3 | Abel example, no candidates, zero mutual friends |
| test_merge_sort.py | 10 | empty, single item, already/reverse sorted, all-equal keys sorted by name, descending with name tie-break, input not modified, top-n of 0/negative/larger than list, 200-item random list matches reference |
| test_trie.py | 6 | empty trie, empty prefix returns all, no match, mixed case, Abel/Abigail ordering, duplicate names |
| test_main.py | 4 | Abel's recommendations, search "Ab", dirty data gives same recommendations, dirty run reports skipped rows |

## Demo result

`python -m src.main` (clean data, 5 users / 5 friendships, 0 skipped):

```
Recommendations for Abel Tadesse (id 1):
    1. Selam Bekele (id 4) - 2 mutual: Ruth Kebede, Liya Daniel
    2. Dawit Alemu (id 5) - 1 mutual: Ruth Kebede
Search "Ab":
    Abel Tadesse (id 1)
```

`python -m src.main --dirty`: **same recommendations and search result**, plus a cleaning report:
1 user row skipped (blank name for id 6). 5 friendship rows skipped (duplicate 1,2; reversed duplicate 2,1; self-link 4,4; unknown user 99; unknown user 6).

## Current challenges

- A wrong import path in `tests/test_graph.py` (`from graph` instead of `from src.graph`) broke the shared test command; fixed in PR #3 and made a team rule.
- Coordinating 8 members whose parts depend on each other: BFS and mutual counting needed the Graph first, so we merged the Graph first and the others pulled it before finishing.
- Keeping main stable with 8 people pushing: we used one branch and one PR per member. A member could still merge their own PR, so for the next phase we will restrict merging to the team lead.
- Agreeing exact return formats (loader report, sort tuples, trie results) so that main.py could connect all the parts without changes.

## Remaining work

- Tkinter GUI screens from the proposal
- Performance testing on large generated datasets
- Friend requests, notifications and dismissed suggestions
- Final complexity analysis
