# Part 51 migration: PART51-20260213-e302664f
from core_v2.services import business_profile
def main():
    business_profile.ensure_tables()
    print("✅ Part51: business_profiles table ready.")
if __name__ == "__main__":
    main()
