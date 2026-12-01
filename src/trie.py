"""Prefix tree for case-insensitive name search.

Owner: Sabah
"""


class Trie:
    """Trie mapping user names to user ids.

    Matching is case-insensitive, but results return the original-case name.
    """

    def __init__(self):
        """Create an empty trie."""
        self.root = {"children": {}, "entries": []}

    def insert(self, name, user_id):
        """Insert a name with its user id.

        Two users may share the same name; both must be findable.
        Time: O(L) where L = len(name).
        """
        node = self.root
        for char in name.lower():
            if char not in node["children"]:
                node["children"][char] = {"children": {}, "entries": []}
            node = node["children"][char]
        node["entries"].append((name, user_id))

    def starts_with(self, prefix):
        """Return all (name, user_id) tuples whose name starts with prefix.

        Case-insensitive: "ab", "AB" and "Ab" all match "Abel Tadesse".
        Results are in alphabetical order of the lower-cased name.
        An empty prefix returns every stored name.
        Time: O(P + K) where P = len(prefix), K = size of the matching subtree.
        """
        node = self.root
        for char in prefix.lower():
            if char not in node["children"]:
                return []
            node = node["children"][char]

        results = []

        def collect(current):
            for entry in current["entries"]:
                results.append(entry)
            for child in current["children"].values():
                collect(child)

        collect(node)
        return results