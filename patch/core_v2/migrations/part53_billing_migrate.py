# Part 53 migration — PART53-20260213-7dac33b5
from core_v2.services import billing
def main():
    billing.ensure_tables()
    print("✅ Part53: billing tables ready + default plans seeded.")
if __name__ == "__main__":
    main()
