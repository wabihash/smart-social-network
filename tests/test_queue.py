"""Tests for src/queue.py (owner: Milki)."""

import unittest

from src.queue import Queue


class TestQueue(unittest.TestCase):
    def test_fifo_order(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        q.enqueue(3)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual(q.dequeue(), 2)
        self.assertEqual(q.size(), 1)

    # TODO edge cases:
    # - new queue is_empty() is True and size() is 0
    # - dequeue on empty queue raises IndexError
    # - queue becomes empty again after dequeuing everything
    # - interleaved enqueue / dequeue keeps FIFO order
    # - large number of items (e.g. 100_000) stays fast
    # - stores any item type (tuples, None)
