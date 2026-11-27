"""0/1 Knapsack using Dynamic Programming - box filling (Phase 2).

Each parcel is an item:  weight = parcel weight,  value = parcel priority.
The vehicle (box) has a fixed weight capacity. A parcel is either taken or
left behind (0/1), never split.
"""


def knapsack_01(weights, values, capacity):
    """Classic bottom-up DP with backtracking.

    dp[i][w] = best total value using the first i parcels with capacity w.
    Time: O(n * W)      Space: O(n * W)

    Returns (best_value, chosen_indices, dp_table).
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                      # option 1: skip parcel
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val       # option 2: take parcel

    # Backtrack: if the value changed between row i-1 and i, parcel i was taken
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_01_space_optimized(weights, values, capacity):
    """Same answer (value only) using ONE row: Space O(W) instead of O(n*W).

    The inner loop runs from high to low capacity so each parcel is used once.
    Cannot backtrack to find WHICH parcels were chosen (that needs the table).
    """
    dp = [0] * (capacity + 1)
    for wt, val in zip(weights, values):
        for w in range(capacity, wt - 1, -1):
            if dp[w - wt] + val > dp[w]:
                dp[w] = dp[w - wt] + val
    return dp[capacity]
