# Part 45 dashboard cache integration: PART45-20260213-97d54523
from .cache import cached

@cached(ttl=15)
def cached_dashboard_stats(original_fn):
    return original_fn()
