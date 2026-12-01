"""Custom FIFO queue (collections.deque is NOT allowed).

Owner: Milki

Implementation: a singly linked list with a head pointer (front, where we
dequeue) and a tail pointer (back, where we enqueue). Both operations only
touch one end of the list, so each is O(1) in the worst case, with no
shifting of elements like list.pop(0) would need.

Time:  enqueue O(1), dequeue O(1), is_empty O(1), size O(1).
Space: O(n) for n items in the queue.
"""


class _Node:
    """One link in the queue: holds an item and a pointer to the next node."""

    __slots__ = ("item", "next")

    def __init__(self, item):
        self.item = item
        self.next = None


class Queue:
    """First-in, first-out queue."""

    def __init__(self):
        """Create an empty queue."""
        self._head = None   # front node (next to be dequeued)
        self._tail = None   # back node (most recently enqueued)
        self._size = 0

    def enqueue(self, item):
        """Add item to the back of the queue. Time: O(1)."""
        node = _Node(item)
        if self._tail is None:      # empty queue: node is both front and back
            self._head = node
        else:
            self._tail.next = node  # link the old back to the new node
        self._tail = node
        self._size += 1

    def dequeue(self):
        """Remove and return the item at the front of the queue.

        Raises:
            IndexError: if the queue is empty.
        Time: O(1).
        """
        if self._head is None:
            raise IndexError("dequeue from empty queue")
        node = self._head
        self._head = node.next
        if self._head is None:      # queue is now empty, so clear the tail too
            self._tail = None
        self._size -= 1
        return node.item

    def is_empty(self):
        """Return True if the queue has no items. Time: O(1)."""
        return self._size == 0

    def size(self):
        """Return the number of items in the queue. Time: O(1)."""
        return self._size
