# Part 47 migration: PART47-20260213-c894c805
from core_v2.services import security

def main():
    security.ensure_tables()
    print("✅ Part47: security tables ready.")

if __name__ == "__main__":
    main()
