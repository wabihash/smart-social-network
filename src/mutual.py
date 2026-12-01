
"""Mutual-friend counting.


"""


def count_mutuals(graph, user, candidates):
    """For each candidate, list the friends they share with `user`.

    Args:
        graph: Graph instance.
        user: User receiving recommendations.
        candidates: Iterable of candidate IDs.

    Returns:
        dict[int, list[int]] mapping candidate ID to shared friend IDs,
        sorted in ascending order.

    Time: O(C * d) for counting, excluding sorting.
    """

    # Step 1: Create an empty dictionary for the results
    mutuals = {}

    # Step 2: Get the friends of the current user
    user_friends = graph.friends_of(user)

    # Step 3: Check every candidate
    for candidate in candidates:

        # Step 4: Get the candidate's friends
        candidate_friends = graph.friends_of(candidate)

        # Step 5: Create an empty list for shared friends
        shared = []

        # Step 6: Compare the two friendship sets
        for friend in user_friends:

            if friend in candidate_friends:
                shared.append(friend)

        # Step 7: Sort shared friends in ascending order
        # Using bubble sort instead of sorted()
        for i in range(len(shared)):
            for j in range(0, len(shared) - i - 1):

                if shared[j] > shared[j + 1]:
                    shared[j], shared[j + 1] = shared[j + 1], shared[j]

        # Step 8: Store the candidate and shared friends
        mutuals[candidate] = shared

    # Step 9: Return the results
    return mutuals
