# -*- coding: utf-8 -*-
"""
Created on Sun Feb  1 12:09:05 2026

@author: i5
"""

import time
import random

# ===========================
# ======= LRU CACHE =========
# ===========================

class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            self.head.prev = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}  # key -> Node
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]

            new_node = self.list.push(key, value)
            self.cache[key] = new_node


# =====================================
# ======= ФУНКЦИИ БЕЗ КЕША ===========
# =====================================

def range_sum_no_cache(array, left, right):
    return sum(array[left:right+1])


def update_no_cache(array, index, value):
    array[index] = value


# =====================================
# ======= ФУНКЦИИ С LRU-КЕШЕМ =========
# =====================================

def range_sum_with_cache(array, left, right, cache):
    key = (left, right)
    result = cache.get(key)

    if result == -1:  # cache miss
        result = sum(array[left:right+1])
        cache.put(key, result)

    return result


def update_with_cache(array, index, value, cache):
    array[index] = value

    # Инвалидация всех диапазонов, содержащих index
    keys_to_delete = []

    for key in list(cache.cache.keys()):
        L, R = key
        if L <= index <= R:
            keys_to_delete.append(key)

    for key in keys_to_delete:
        node = cache.cache[key]
        cache.list.remove(node)
        del cache.cache[key]


# =====================================
# ======= ГЕНЕРАТОР ЗАПРОСОВ ==========
# =====================================

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]

    queries = []

    for _ in range(q):
        if random.random() < p_update:  # Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # Range
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)

            queries.append(("Range", left, right))

    return queries


# =====================================
# ======= ОСНОВНОЙ ТЕСТ ===============
# =====================================

def run_test():
    N = 100_000
    Q = 50_000
    K = 1000  # ёмкость кеша

    print("Генерация массива и запросов...")
    array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    # ---- ТЕСТ БЕЗ КЕША ----
    arr1 = array.copy()

    start = time.time()
    for q in queries:
        if q[0] == "Range":
            _, L, R = q
            range_sum_no_cache(arr1, L, R)
        else:
            _, idx, val = q
            update_no_cache(arr1, idx, val)
    no_cache_time = time.time() - start

    # ---- ТЕСТ С LRU-КЕШЕМ ----
    arr2 = array.copy()
    cache = LRUCache(K)

    start = time.time()
    for q in queries:
        if q[0] == "Range":
            _, L, R = q
            range_sum_with_cache(arr2, L, R, cache)
        else:
            _, idx, val = q
            update_with_cache(arr2, idx, val, cache)
    cache_time = time.time() - start

    # ---- ВЫВОД РЕЗУЛЬТАТОВ ----
    speedup = no_cache_time / cache_time if cache_time > 0 else float('inf')

    print("\nРЕЗУЛЬТАТИ ТЕСТУВАННЯ")
    print("--------------------------------")
    print(f"Без кешу : {no_cache_time:6.2f} c")
    print(f"LRU-кеш  : {cache_time:6.2f} c")
    print(f"Прискорення ×{speedup:.2f}")
    print("--------------------------------")


if __name__ == "__main__":
    run_test()