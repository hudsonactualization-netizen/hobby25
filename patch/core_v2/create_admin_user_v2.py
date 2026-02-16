from core_v2.services import auth as authsvc
import sys

if len(sys.argv) < 3:
    print("Usage: python core_v2/create_admin_user_v2.py email password")
    sys.exit(1)

email = sys.argv[1].strip().lower()
pw = sys.argv[2]

authsvc.create_user(email, pw, role="admin")
print("✅ Admin user ready:", email)
