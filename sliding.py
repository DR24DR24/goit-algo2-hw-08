# -*- coding: utf-8 -*-
"""
Created on Sun Feb  1 12:19:09 2026

@author: i5
"""

import random
from typing import Dict
import time
from collections import deque

class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # user_id -> deque of timestamps
        self.requests: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """Видаляє застарілі запити з вікна користувача."""
        if user_id not in self.requests:
            return

        window = self.requests[user_id]

        # Видаляємо всі timestamps, що вийшли за межі вікна
        while window and window[0] <= current_time - self.window_size:
            window.popleft()

        # Якщо після очищення вікно порожнє — видаляємо користувача зі структури
        if not window:
            del self.requests[user_id]

    def can_send_message(self, user_id: str) -> bool:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        # Якщо користувача ще немає — це перше повідомлення -> дозволяємо
        if user_id not in self.requests:
            return True

        # Дозволяємо, якщо в поточному вікні менше max_requests
        return len(self.requests[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        current_time = time.time()

        if not self.can_send_message(user_id):
            return False

        # Ініціалізуємо deque, якщо це перше повідомлення користувача
        if user_id not in self.requests:
            self.requests[user_id] = deque()

        # Записуємо час повідомлення
        self.requests[user_id].append(current_time)
        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        # Якщо користувач може відправити — чекати не потрібно
        if user_id not in self.requests or len(self.requests[user_id]) < self.max_requests:
            return 0.0

        # Беремо найстаріше повідомлення у вікні
        oldest = self.requests[user_id][0]
        wait_time = self.window_size - (current_time - oldest)

        return max(0.0, wait_time)


# Демонстрація роботи
def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Невелика затримка між повідомленнями для реалістичності
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()