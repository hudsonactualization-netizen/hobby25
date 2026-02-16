# Part 56 migration — PART56-20260213-90d39f9e
from core_v2.services import site_forms
def main():
    site_forms.ensure_tables()
    print("✅ Part56: site forms tables ready.")
if __name__ == "__main__":
    main()
