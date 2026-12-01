"""Custom FIFO queue (collections.deque is NOT allowed).

Owner: Milki

Hint: a linked list with head/tail pointers, or a Python list plus a moving
front index, both give O(1) (amortised) enqueue and dequeue.
"""


class Queue:
    """First-in, first-out queue."""

    def __init__(self):
        """Create an empty queue."""
        raise NotImplementedError

    def enqueue(self, item):
        """Add item to the back of the queue. Time: O(1)."""
        raise NotImplementedError

    def dequeue(self):
        """Remove and return the item at the front of the queue.

        Raises:
            IndexError: if the queue is empty.
        Time: O(1).
        """
        raise NotImplementedError

    def is_empty(self):
        """Return True if the queue has no items. Time: O(1)."""
        raise NotImplementedError

    def size(self):
        """Return the number of items in the queue. Time: O(1)."""
        raise NotImplementedError
