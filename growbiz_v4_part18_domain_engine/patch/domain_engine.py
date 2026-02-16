
import uuid
def generate_verification_token():
    return "growbiz-verify=" + uuid.uuid4().hex[:16]
