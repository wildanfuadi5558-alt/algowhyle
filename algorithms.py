from typing import List, Callable, Any, Optional, Tuple

def linear_search(data: List[dict], key: str, key_getter: Callable[[dict], Any]) -> Optional[Tuple[int, dict]]:
    for i, it in enumerate(data):
        if str(key_getter(it)) == str(key):
            return i, it
    return None

def merge_sort(arr: List[dict], key_getter: Callable[[dict], Any]) -> List[dict]:
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key_getter)
    right = merge_sort(arr[mid:], key_getter)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if str(key_getter(left[i])) <= str(key_getter(right[j])):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:]); merged.extend(right[j:])
    return merged

def insertion_sort(arr: List[dict], key_getter: Callable[[dict], Any]) -> List[dict]:
    a = arr[:]
    for i in range(1, len(a)):
        key_item = a[i]
        j = i - 1
        while j >= 0 and str(key_getter(a[j])) > str(key_getter(key_item)):
            a[j+1] = a[j]
            j -= 1
        a[j+1] = key_item
    return a

def bubble_sort(arr: List[dict], key_getter: Callable[[dict], Any]) -> List[dict]:
    a = arr[:]
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if str(key_getter(a[j])) > str(key_getter(a[j+1])):
                a[j], a[j+1] = a[j+1], a[j]
                swapped = True
        if not swapped:
            break
    return a

def selection_sort(arr: List[dict], key_getter: Callable[[dict], Any]) -> List[dict]:
    a = arr[:]
    n = len(a)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            if str(key_getter(a[j])) < str(key_getter(a[min_idx])):
                min_idx = j
        a[i], a[min_idx] = a[min_idx], a[i]
    return a

def apply_sort(data: List[dict], method: str, key_getter: Callable[[dict], Any], order: str = "asc") -> List[dict]:
    if method == "merge":
        sorted_data = merge_sort(data, key_getter)
    elif method == "insertion":
        sorted_data = insertion_sort(data, key_getter)
    elif method == "bubble":
        sorted_data = bubble_sort(data, key_getter)
    elif method == "selection":
        sorted_data = selection_sort(data, key_getter)
    else:
        sorted_data = data[:]
    if order == "desc":
        sorted_data.reverse()
    return sorted_data
