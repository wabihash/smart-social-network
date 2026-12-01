"""Tests for src/queue.py (owner: Milki)."""

import ast
import inspect
import time
import unittest

import src.queue as queue_module
from src.queue import Queue


def imported_modules(module):
    """Return every module name imported by `module` (parsed, not text-searched)."""
    tree = ast.parse(inspect.getsource(module))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module or "")
    return names


class TestQueue(unittest.TestCase):
    def test_fifo_order(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        q.enqueue(3)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual(q.dequeue(), 2)
        self.assertEqual(q.size(), 1)

    def test_new_queue_is_empty(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        self.assertEqual(q.size(), 0)

    def test_dequeue_empty_raises_index_error(self):
        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_empty_again_after_dequeuing_everything(self):
        q = Queue()
        for i in range(3):
            q.enqueue(i)
        for _ in range(3):
            q.dequeue()
        self.assertTrue(q.is_empty())
        self.assertEqual(q.size(), 0)
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_reuse_after_emptying(self):
        q = Queue()
        q.enqueue("a")
        q.dequeue()
        q.enqueue("b")
        q.enqueue("c")
        self.assertEqual(q.dequeue(), "b")
        self.assertEqual(q.dequeue(), "c")
        self.assertTrue(q.is_empty())

    def test_interleaved_enqueue_dequeue_keeps_fifo(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        self.assertEqual(q.dequeue(), 1)
        q.enqueue(3)
        q.enqueue(4)
        self.assertEqual(q.dequeue(), 2)
        self.assertEqual(q.dequeue(), 3)
        q.enqueue(5)
        self.assertEqual(q.dequeue(), 4)
        self.assertEqual(q.dequeue(), 5)
        self.assertTrue(q.is_empty())

    def test_size_tracks_enqueue_and_dequeue(self):
        q = Queue()
        for i in range(5):
            q.enqueue(i)
            self.assertEqual(q.size(), i + 1)
        q.dequeue()
        self.assertEqual(q.size(), 4)
        self.assertFalse(q.is_empty())

    def test_large_number_of_items_is_fast(self):
        n = 100_000
        q = Queue()
        start = time.perf_counter()
        for i in range(n):
            q.enqueue(i)
        self.assertEqual(q.size(), n)
        for i in range(n):
            self.assertEqual(q.dequeue(), i)
        elapsed = time.perf_counter() - start
        self.assertTrue(q.is_empty())
        # O(1) operations: 100k items should take well under a couple of seconds.
        self.assertLess(elapsed, 2.0)

    def test_stores_any_item_type(self):
        q = Queue()
        items = [(1, 0), None, "text", [1, 2], {"k": "v"}, 0, False]
        for item in items:
            q.enqueue(item)
        for item in items:
            self.assertEqual(q.dequeue(), item)
        self.assertTrue(q.is_empty())

    def test_none_item_does_not_look_empty(self):
        q = Queue()
        q.enqueue(None)
        self.assertFalse(q.is_empty())
        self.assertEqual(q.size(), 1)
        self.assertIsNone(q.dequeue())
        self.assertTrue(q.is_empty())

    def test_does_not_use_collections_deque(self):
        self.assertNotIn("collections", imported_modules(queue_module))


if __name__ == "__main__":
    unittest.main()
