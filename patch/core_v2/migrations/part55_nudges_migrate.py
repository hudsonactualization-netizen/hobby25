# Part 55 migration — PART55-20260213-0ca85761
from core_v2.services import nudges
def main():
    nudges.ensure_tables()
    print("✅ Part55: nudges tables ready.")
if __name__ == "__main__":
    main()
