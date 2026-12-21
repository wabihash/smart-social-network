# Friend recommendations: BFS and queue

The recommender finds people who are two friendship links away from the signed-in member. It first records direct friends, then follows those friends' links to find candidates. Direct friends and the starting member are excluded from the recommendation set. Candidates reached through more than one path are included once.

The traversal is breadth-first search (BFS). Each queue entry contains a member ID and its current depth. A visited set is updated when a member is enqueued, which prevents cycles and duplicate visits. The search stops expanding a member at depth two, so it cannot return people more than two links away. The result contains the direct-friend set and the friend-of-friend candidate set; mutual-friend counting and ranking are handled by their respective project modules.

The BFS uses the project's custom FIFO queue, implemented as a singly linked list with head and tail pointers. Enqueue appends at the tail and dequeue removes from the head, so both operations take O(1) time. The queue tracks its size directly and raises `IndexError` when dequeue is called while empty. No standard-library deque is used.

For a general traversal reaching V vertices and inspecting E edges, BFS takes O(V + E) time and O(V) additional space for its visited set and queue. This implementation stops after two links, so it visits only the start member, their direct friends, and the friends of those friends; its actual work is proportional to the edges inspected in that neighborhood. The queue stores at most the members reached within that depth limit.

The implementation covers isolated and unknown starting IDs, cycles, duplicate paths, exclusion of direct friends, and the depth-two boundary. Runtime measurements are reserved for the presenting laptop and are not included in this chapter.
