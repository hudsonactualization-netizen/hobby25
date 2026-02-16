import os, base64

try:
    from cryptography.fernet import Fernet
    HAS_FERNET = True
except Exception:
    HAS_FERNET = False

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
KEY_FILE = os.path.join(DATA_DIR, ".master_key")

def _ensure_key():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(KEY_FILE):
        if HAS_FERNET:
            key = Fernet.generate_key()
            open(KEY_FILE, "wb").write(key)
        else:
            # fallback weak key (dev only)
            open(KEY_FILE, "wb").write(b"DEV_ONLY_WEAK_KEY_32BYTES_____")
    return open(KEY_FILE, "rb").read()

def encrypt(value: str) -> str:
    key = _ensure_key()
    if HAS_FERNET:
        f = Fernet(key)
        return f.encrypt(value.encode()).decode()
    else:
        return base64.b64encode(value.encode()).decode()

def decrypt(value: str) -> str:
    key = _ensure_key()
    if HAS_FERNET:
        f = Fernet(key)
        return f.decrypt(value.encode()).decode()
    else:
        return base64.b64decode(value.encode()).decode()
