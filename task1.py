import time
import random


# 1. QUICK SORT
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    center = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + center + quick_sort(right)


# 2. BUBBLE SORT
def bubble_sort(arr):
    arr_copy = arr.copy()
    n = len(arr_copy)
    for run in range(n - 1):
        for j in range(n - 1 - run):
            if arr_copy[j] > arr_copy[j + 1]:
                arr_copy[j], arr_copy[j + 1] = arr_copy[j + 1], arr_copy[j]
    return arr_copy


# 3. INSERTION SORT
def insertion_sort(arr):
    arr_copy = arr.copy()
    for i in range(1, len(arr_copy)):
        current_value = arr_copy[i]
        position = i
        while position > 0 and arr_copy[position - 1] > current_value:
            arr_copy[position] = arr_copy[position - 1]
            position -= 1
        arr_copy[position] = current_value
    return arr_copy


# 4. SELECTION SORT
def selection_sort(arr):
    arr_copy = arr.copy()
    n = len(arr_copy)
    for i in range(n):
        min_value = i
        for j in range(i, n):
            if arr_copy[j] < arr_copy[min_value]:
                min_value = j
        arr_copy[i], arr_copy[min_value] = arr_copy[min_value], arr_copy[i]
    return arr_copy


# 5. MERGE SORT
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)


def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    if i < len(left):
        result += left[i:]
    if j < len(right):
        result += right[j:]
    return result


# ТЕСТИРОВАНИЕ
def test_sort(algorithm, arr):
    start = time.time()
    result = algorithm(arr)
    elapsed = time.time() - start
    return elapsed if result == sorted(arr) else None


# Генерация случайных данных
def generate_random_data(size):
    return [random.randint(0, size) for _ in range(size)]


# Основная функция
def run_comparison():
    algorithms = [
        (quick_sort, "Quick Sort"),
        (bubble_sort, "Bubble Sort"),
        (insertion_sort, "Insertion Sort"),
        (selection_sort, "Selection Sort"),
        (merge_sort, "Merge Sort")
    ]

    sizes = [100, 5000]

    print(f"{'Algorithm':<20} {'100':<12} {'5000':<12}")
    print("-" * 44)

    for algorithm, name in algorithms:
        times = []
        for size in sizes:
            if size == 5000 and name in ["Bubble Sort", "Selection Sort"]:
                times.append("слишком медленно")
            else:
                data = generate_random_data(size)
                t = test_sort(algorithm, data)
                times.append(f"{t:.4f}" if t else "error")
        print(f"{name:<20} {times[0]:<12} {times[1]:<12}")


# Запуск
if __name__ == "__main__":
    random.seed(10)
    run_comparison()
