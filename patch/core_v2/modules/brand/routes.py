# Part 61 Brand routes — PART61-20260213-b8cffe6e
from flask import Blueprint, request, redirect, Response, render_template
from ..services.branding import get_branding, set_branding

bp = Blueprint("brand", __name__)

@bp.get("/brand.css")
def brand_css():
    b = get_branding("global")
    css = f":root{{--brand-accent:{b['accent']};--brand-name:'{b['brand_name']}';}}"
    return Response(css, mimetype="text/css")

@bp.get("/admin/brand")
def admin_brand():
    b = get_branding("global")
    return render_template("admin_brand.html", b=b)

@bp.post("/admin/brand")
def admin_brand_save():
    brand_name = request.form.get("brand_name","GrowBiz").strip() or "GrowBiz"
    logo_url = request.form.get("logo_url","").strip()
    accent = request.form.get("accent","#2563eb").strip() or "#2563eb"
    hide_watermark = 1 if request.form.get("hide_watermark") == "1" else 0
    set_branding(brand_name, logo_url, accent, hide_watermark, scope="global")
    return redirect("/admin/brand")
