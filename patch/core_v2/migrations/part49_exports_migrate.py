# Part 49 migration: PART49-20260213-cbaf3f62
from core_v2.services import site_export
def main():
    site_export.ensure_tables()
    print("✅ Part49: export_jobs table ready.")
if __name__ == "__main__":
    main()
