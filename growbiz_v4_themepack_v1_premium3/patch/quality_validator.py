REQUIRED_META_KEYS = ["title","description","og_title","og_description","og_url","og_image","lang","schema_json"]

def validate_context(meta: dict, business: dict, theme: dict):
    missing = [k for k in REQUIRED_META_KEYS if k not in meta or not str(meta.get(k,"")).strip()]
    if missing:
        raise ValueError("Missing meta keys: " + ", ".join(missing))
    if not business.get("business_name"):
        raise ValueError("Missing business_name")
    if not business.get("whatsapp_link"):
        raise ValueError("Missing whatsapp_link")
    if not theme.get("colors",{}).get("primary"):
        raise ValueError("Missing theme primary color")
    return True
