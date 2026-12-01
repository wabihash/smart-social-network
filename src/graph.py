# Undirected friendship graph stored as an adjacency list (dictionary of sets).

class Graph:
    # Represents an undirected graph of users.

    def __init__(self):
        self._adj = {}      # user id -> set of friend ids
        self._names = {}    # user id -> display name

    def add_user(self, user_id, name):
        # Add a user. If the ID already exists, leave it unchanged.
        if user_id in self._names:
            return False

        self._names[user_id] = name
        self._adj[user_id] = set()
        return True

    def has_user(self, user_id):
        # Check whether a user exists.
        return user_id in self._names

    def add_friendship(self, a, b):
        # Add a two-way friendship between users.
        # Reject self-links, unknown users, and duplicate friendships.
        if a == b:
            return False

        if not self.has_user(a) or not self.has_user(b):
            return False

        if b in self._adj[a]:
            return False

        self._adj[a].add(b)
        self._adj[b].add(a)
        return True

    def remove_friendship(self, a, b):
        # Remove the friendship between two users.
        if not self.has_user(a) or not self.has_user(b):
            return False

        if b not in self._adj[a]:
            return False

        self._adj[a].remove(b)
        self._adj[b].remove(a)
        return True

    def friends_of(self, user_id):
        # Return a copy of the user's friends.
        # Return an empty set if the user does not exist.
        return set(self._adj.get(user_id, ()))

    def are_friends(self, a, b):
        # Check whether two users are friends.
        return a in self._adj and b in self._adj[a]

    def name_of(self, user_id):
        # Return the user's name, or None if the user does not exist.
        return self._names.get(user_id)

    def users(self):
        # Return a list of all user IDs.
        return list(self._names)

    def display(self):
        # Display all users and their friendships.
        if not self._names:
            return "(empty network)"

        lines = []

        for uid in self._names:
            friends = ", ".join(
                self._names[f] for f in sorted(self._adj[uid])
            )

            lines.append(f"{self._names[uid]} ({uid}): {friends}")

        return "\n".join(lines)
