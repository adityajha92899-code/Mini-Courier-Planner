"""Merge Sort - used to prioritise parcels (Phase 2).

Why Merge Sort?
  * Guaranteed O(n log n) in best, average and worst case.
  * Stable: parcels with equal keys keep their original order.
  * Easy to explain and trace in a viva.
"""


def merge_sort(items, key=lambda x: x):
    """Return a NEW sorted list (ascending by `key`). Input is not modified."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    """Merge two already-sorted lists into one sorted list."""
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        # "<=" keeps the sort STABLE (left element wins on ties)
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
