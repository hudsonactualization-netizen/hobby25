import time
from typing import Any, Callable, Dict, Tuple

class TTLCache:
    def __init__(self):
        self._store: Dict[str, Tuple[float, Any]] = {}

    def get(self, key: str):
        item = self._store.get(key)
        if not item:
            return None
        exp, val = item
        if time.time() > exp:
            self._store.pop(key, None)
            return None
        return val

    def set(self, key: str, val: Any, ttl_sec: int = 10):
        self._store[key] = (time.time() + ttl_sec, val)

cache = TTLCache()

def cached(key: str, ttl_sec: int):
    def deco(fn: Callable[[], Any]):
        def wrapper():
            v = cache.get(key)
            if v is not None:
                return v
            v = fn()
            cache.set(key, v, ttl_sec=ttl_sec)
            return v
        return wrapper
    return deco
