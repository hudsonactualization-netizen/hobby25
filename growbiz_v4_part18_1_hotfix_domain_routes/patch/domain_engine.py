import uuid

DOMAIN_STATES = ["inactive","pending_dns","verifying","verified","provisioning","live","error"]

def generate_verification_token():
    return "growbiz-verify=" + uuid.uuid4().hex[:16]

def expected_dns_records(token: str):
    return [
        {"type":"CNAME","name":"www","value":"sites.growbiz.site"},
        {"type":"TXT","name":"@","value":token},
    ]
