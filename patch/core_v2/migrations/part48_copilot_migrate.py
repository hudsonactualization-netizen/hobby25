# Part 48 migration: PART48-20260213-0f41f7c5
from core_v2.services import copilot
def main():
    copilot.ensure_tables()
    print("✅ Part48: copilot tables ready.")
if __name__ == "__main__":
    main()
