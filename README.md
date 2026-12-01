# Smart Social Network: Friend Recommendation System

DSA course project. The program loads users and friendships from CSV files, cleans the data, builds an undirected graph, and recommends "people you may know" for a user, ranked by number of mutual friends. It also offers case-insensitive name search by prefix.

Only the Python standard library is used. The core data structures are written by hand: no `collections.deque`, no `sorted()` or `list.sort()` in the ranking code.

## How it works

1. **Load + clean** (`loader.py`): read the CSVs and drop bad rows (blank names, duplicates, self-links, unknown IDs).
2. **Graph** (`graph.py`): adjacency list, `dict[int, set[int]]`.
3. **BFS to depth 2** (`bfs.py` + `queue.py`): find direct friends and friends of friends.
4. **Mutual friends** (`mutual.py`): for each candidate, list the friends they share with the user.
5. **Rank** (`merge_sort.py`): sort by mutual count, highest first, ties broken by name A to Z. Take the top N.
6. **Search** (`trie.py`): prefix search over names.

## Running

From the project root:

```bash
python -m src.main            # clean data
python -m src.main --dirty    # dirty data (should give the same recommendations)
python -m unittest discover -s tests -t .   # run all tests
```

Expected output on clean data, once everything is implemented:

```
Recommendations for Abel Tadesse (id 1):
    1. Selam Bekele (id 4) - 2 mutual: Ruth Kebede, Liya Daniel
    2. Dawit Alemu (id 5) - 1 mutual: Ruth Kebede

Search "Ab":
    Abel Tadesse (id 1)
```

## Project layout

```
src/
  graph.py        Graph class
  loader.py       CSV loading + cleaning
  queue.py        custom FIFO Queue
  bfs.py          bfs_depth2
  mutual.py       count_mutuals
  merge_sort.py   merge_sort, top_n
  trie.py         Trie
  main.py         entry point
tests/            one test file per src file
data/             clean and dirty CSV data
```

## Owners

| File / area | Owner |
|---|---|
| `src/graph.py` | Kidus |
| `src/loader.py` | Rebira |
| `src/queue.py`, `src/bfs.py` | Milki |
| `src/mutual.py` | Mariamawit |
| `src/merge_sort.py` | Melat |
| `src/trie.py` | Sabah |
| Integration tests (`tests/test_main.py`) | Sara |
| Merging PRs, `PROGRESS.md` report | Wabi |

Each owner also owns the matching `tests/test_<file>.py`. `src/main.py` is already written and only changes if the team agrees.

**Deadlines (LT):** Kidus's PR by 11:30 (everyone else depends on the Graph). Rebira, Milki, Mariamawit, Melat and Sabah open their PRs between 11:30 and 1:30. Sara opens hers after 1:30, once the others are merged.

## Complexity

V = number of users, E = number of friendships, d = degree of a user, C = number of candidates, n = items to sort, L = length of a name, P = length of a prefix, K = size of the matching subtree.

| Operation | Time | Space |
|---|---|---|
| `Graph.add_user` / `add_friendship` | O(1) avg | O(V + E) total |
| `Graph.are_friends` / `name_of` | O(1) avg | - |
| `Graph.friends_of` | O(d) (copy) | O(d) |
| `load_users` / `load_friendships` | O(rows) | O(rows) |
| `Queue.enqueue` / `dequeue` / `size` | O(1) | O(items) |
| `bfs_depth2` | O(V + E) worst case | O(V) |
| `count_mutuals` | O(C · d) | O(C · d) |
| `merge_sort` | O(n log n) | O(n) |
| `top_n` | O(n) | O(n) |
| `Trie.insert` | O(L) | O(L) per name |
| `Trie.starts_with` | O(P + K) | O(K) |

See [CONTRIBUTING.md](CONTRIBUTING.md) for team rules and [PROGRESS.md](PROGRESS.md) for status.
