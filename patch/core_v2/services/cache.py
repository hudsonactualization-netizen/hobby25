# Part 45: PART45-20260213-97d54523
import time
from functools import wraps

_cache_store = {}

def cache_get(key):
    item = _cache_store.get(key)
    if not item:
        return None
    value, expires = item
    if expires and time.time() > expires:
        del _cache_store[key]
        return None
    return value

def cache_set(key, value, ttl=None):
    expires = time.time() + ttl if ttl else None
    _cache_store[key] = (value, expires)

def cached(ttl=10):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__name__}:{args}:{kwargs}"
            cached_val = cache_get(key)
            if cached_val is not None:
                return cached_val
            result = fn(*args, **kwargs)
            cache_set(key, result, ttl)
            return result
        return wrapper
    return decorator
