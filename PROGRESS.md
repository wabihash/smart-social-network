# Progress Report (Phase 2 and Phase 3)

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

The remaining work above was finished in Phase 3 (see below). The GUI was built as a React web app instead of Tkinter.

---

# Phase 3: Integration and Complexity Analysis

Merged into `main` in PR #29.

## What was integrated

| Screen | What it does | Algorithm behind it |
|---|---|---|
| 01 to 03 Welcome, Sign up, Log in | accounts stored in Neon, PBKDF2 password hashes | — |
| 04 Home, 05 People you may know | ranked friend suggestions | BFS depth 2, mutual counting, merge sort |
| 06 Search | names starting with what you type | Trie prefix search |
| 07 Why suggested, 08 Mutual friends | the path You → friend → them, and every shared friend | BFS, mutual counting |
| 09 My friends, 10 Friend requests | add, remove, accept, decline | Graph, custom Queue (requests) |
| 11 Notifications | friend request, accepted request and new-suggestion messages | Saved in a database table, newest first; new-suggestion messages come from BFS and mutual counting |
| 12 My network | you, your friends and people two steps away | Graph, BFS |
| 13 Dismissed | hide or restore a suggestion | — |
| 14 Edit profile, 15 Settings | name, bio, email, photo | — |
| 16 Load data | the loader's cleaning report on the dirty tables in Neon | CSV/DB loader |
| 17 Performance | times every algorithm at 100 to 10,000 users, and again with 10, 50 and 100 friends each, and compares the measured growth with the Big-O growth | all of the above |

The app is a React front end (`frontend/`) talking to a FastAPI back end (`src/api.py`); all data lives in Neon PostgreSQL. See the README for how to run it.

## Test results

| Suite | Command | Result |
|---|---|---|
| Python unit and API tests | `python -m unittest discover -s tests -t .` | 199 passed |
| Frontend tests | `cd frontend && npm test` | 17 passed |
| End-to-end demo in a real browser | `cd frontend && npm run e2e` | 17 of 17 passed (on a local PostgreSQL copy; the earlier 16 also passed against Neon) |

## Experimental evaluation

`python -m benchmarks.bench_all`, or screen 17 in the app. Random networks with 5 random friendships per user, so about 10 friends each (every friendship counts for both people), median of 3 runs:

| Operation | 100 users | 1,000 | 5,000 | 10,000 |
|---|---|---|---|---|
| Build the graph | 0.156 ms | 1.72 ms | 12.5 ms | 42.1 ms |
| Build the trie | 0.090 ms | 0.898 ms | 4.81 ms | 13.0 ms |
| BFS, two steps | 0.049 ms | 0.038 ms | 0.058 ms | 0.037 ms |
| Count mutual friends | 0.040 ms | 0.095 ms | 0.166 ms | 0.074 ms |
| Merge sort candidates | 0.052 ms | 0.164 ms | 0.197 ms | 0.135 ms |
| Trie prefix search | 0.024 ms | 0.422 ms | 1.30 ms | 2.36 ms |
| Full recommendation | 0.126 ms | 0.366 ms | 0.597 ms | 0.248 ms |

(Measured on one machine; numbers differ slightly on each run and laptop.)

**Second test: the same 10,000 users, more friends each.** The first test changes only the number of users. This one keeps the users and changes only the friends. The same command prints it after the first table, and on screen 17 it is the *Run friends test* button. Median of 3 runs:

| Operation | 10 friends | 50 friends | 100 friends |
|---|---|---|---|
| Build the graph | 26.3 ms | 190 ms | 439 ms |
| BFS, two steps | 0.036 ms | 1.24 ms | 3.65 ms |
| Count mutual friends | 0.069 ms | 9.16 ms | 54.2 ms |
| Merge sort candidates | 0.113 ms | 4.28 ms | 13.2 ms |
| Full recommendation | 0.259 ms | 16.2 ms | 83.3 ms |

(Measured in a separate run from the first table, so the 10-friends column is close to its 10,000-users column but not equal. The trie is left out because names don't depend on friendships.)

## Comparison and interpretation

- Building the graph and the trie touch every user and friendship, so they grow with the network, as O(V + E) and O(L) predict.
- BFS, mutual counting and the full recommendation only visit one user's friends and friends of friends. With about 10 friends per user that neighbourhood stays the same size, so the time stays under 1 ms at every network size.
- With more friends per user, those same steps do grow. From 10 to 100 friends (10×), BFS took about 100× longer, because it visits friends of friends, about d² people. Mutual counting grew the most, because it has more candidates and also compares more friends for each one. For the timed user, the candidates (C) went from 93 to 6,455 and the friends (d) from 8 to 106. The bubble sort was not the reason: each candidate shared only 1 or 2 friends on average, so the worst case O(C · d²) was not reached. So the cost of a recommendation depends on how many friends people have, not only on how many users there are.
- Trie search grew about 100× for 100× more users, although its worst case is O(P + K + R²). The benchmark names come out of the trie already in order, which is the best case of the insertion sort, O(R).

## Limitations and improvements

- **People with many friends cost more.** With about 100 friends each, one full recommendation took about 83 ms instead of under 1 ms, and most of it was mutual counting. That is still fast for a click, but it would keep growing. A limit on the number of candidates checked would keep it small.
- **Bottleneck: the database, not the algorithms.** With about 10 friends per user the algorithms take under 1 ms, but each click first took 2 to 8 seconds, because every API call made several round trips to Neon. Fix: read results are kept in memory for 10 seconds and emptied on every change; reads skip BEGIN/COMMIT. Repeat calls went from seconds to under 0.01 s.
- Neon puts the database to sleep after about 5 minutes; waking took about 12 s. Fix: the API sends a tiny query every 4 minutes while it runs.
- The graph is rebuilt from the database for each uncached request, O(V + E). For a much larger network it should be kept in memory and updated on each change.
- The bubble sort in mutual counting (O(d²) per candidate) and the insertion sort in trie search (O(R²)) could be replaced by the project's merge sort.
