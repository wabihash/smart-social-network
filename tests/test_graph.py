import unittest
from src.graph import Graph


def make_abel_graph():
    g = Graph()
    for uid, name in [(1, "Abel Tadesse"), (2, "Ruth Kebede"), (3, "Liya Daniel"),
                      (4, "Selam Bekele"), (5, "Dawit Alemu")]:
        g.add_user(uid, name)
    for a, b in [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]:
        g.add_friendship(a, b)
    return g


class TestGraph(unittest.TestCase):
    def test_empty_graph(self):
        g = Graph()
        self.assertEqual(g.display(), "(empty network)")
        self.assertEqual(g.friends_of(1), set())

    def test_add_user(self):
        g = Graph()
        self.assertTrue(g.add_user(1, "Abel"))
        self.assertTrue(g.has_user(1))

    def test_duplicate_user_ignored(self):
        g = Graph()
        g.add_user(1, "Abel")
        self.assertFalse(g.add_user(1, "Someone Else"))
        self.assertEqual(g.name_of(1), "Abel")        # original name kept

    def test_duplicate_user_keeps_friendships(self):
        g = make_abel_graph()
        g.add_user(1, "Abel Again")                   # must not erase friends
        self.assertEqual(g.friends_of(1), {2, 3})

    def test_friendship_is_undirected(self):
        g = Graph()
        g.add_user(1, "A")
        g.add_user(2, "B")
        g.add_friendship(1, 2)
        self.assertIn(2, g.friends_of(1))
        self.assertIn(1, g.friends_of(2))             # the other direction

    def test_duplicate_edge_ignored(self):
        g = Graph()
        g.add_user(1, "A")
        g.add_user(2, "B")
        self.assertTrue(g.add_friendship(1, 2))
        self.assertFalse(g.add_friendship(1, 2))
        self.assertFalse(g.add_friendship(2, 1))      # reversed is the same edge
        self.assertEqual(g.friends_of(1), {2})

    def test_self_loop_rejected(self):
        g = Graph()
        g.add_user(1, "A")
        self.assertFalse(g.add_friendship(1, 1))
        self.assertEqual(g.friends_of(1), set())

    def test_unknown_user_rejected(self):
        g = Graph()
        g.add_user(1, "A")
        self.assertFalse(g.add_friendship(1, 99))
        self.assertEqual(g.friends_of(1), set())

    def test_isolated_user_has_no_friends(self):
        g = Graph()
        g.add_user(1, "A")
        self.assertEqual(g.friends_of(1), set())

    def test_remove_friendship(self):
        g = make_abel_graph()
        self.assertTrue(g.remove_friendship(1, 2))
        self.assertFalse(g.are_friends(1, 2))
        self.assertFalse(g.are_friends(2, 1))         # both sides removed

    def test_remove_missing_edge(self):
        g = make_abel_graph()
        self.assertFalse(g.remove_friendship(1, 5))

    def test_remove_unknown_user(self):
        g = make_abel_graph()
        self.assertFalse(g.remove_friendship(1, 99))
        self.assertEqual(g.friends_of(1), {2, 3})     # nothing was changed

    def test_abel_graph_shape(self):
        g = make_abel_graph()
        self.assertEqual(g.friends_of(2), {1, 4, 5})
        self.assertEqual(g.friends_of(4), {2, 3})

    def test_friends_of_returns_copy(self):
        g = make_abel_graph()
        g.friends_of(1).add(999)                      # try to sabotage
        self.assertEqual(g.friends_of(1), {2, 3})

    def test_name_of(self):
        g = make_abel_graph()
        self.assertEqual(g.name_of(1), "Abel Tadesse")
        self.assertIsNone(g.name_of(99))              # unknown user

    def test_display_with_data(self):
        g = make_abel_graph()
        text = g.display()
        self.assertIn("Abel Tadesse (1): Ruth Kebede, Liya Daniel", text)
        self.assertIn("Dawit Alemu (5): Ruth Kebede", text)
        self.assertEqual(len(text.split("\n")), 5)    # one line per user


if __name__ == "__main__":
    unittest.main()
