# Part 67 migration — PART67-20260213-dbb4ddbe
from core_v2.services.async_tasks import ensure_tables
ensure_tables()
print("Async tasks table ready.")
