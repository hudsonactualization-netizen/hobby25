from flask import Blueprint, render_template

bp = Blueprint("portal", __name__)

@bp.get("/portal")
def portal_home():
    tiles = [
        {"name":"Invoices & Quotes", "desc":"Create invoices/quotes and export PDFs.", "href":"/invoices"},
        {"name":"Bookings", "desc":"Create booking links and manage appointments.", "href":"/book"},
        {"name":"LeadGen CRM", "desc":"Track leads + outreach in one place.", "href":"/leads"},
        {"name":"Website Generator", "desc":"Generate a modern site + publish.", "href":"/admin/theme"},
        {"name":"Packages", "desc":"Request packages and auto-fulfill starter site.", "href":"/packages"},
        {"name":"Referrals", "desc":"Invite others, earn credits, anti-fraud.", "href":"/referrals"},
        {"name":"Upgrade", "desc":"See premium features and unlock more.", "href":"/upgrade"},
    ]
    return render_template("portal_home.html", tiles=tiles)

@bp.get("/portal/quickstart")
def portal_quickstart():
    steps = [
        {"title":"1) Create your first invoice", "link":"/invoices/new"},
        {"title":"2) Add one lead", "link":"/leads/new"},
        {"title":"3) Make a booking link", "link":"/book/new"},
        {"title":"4) Generate a starter site", "link":"/admin/theme/preview?theme=luxe_minimal"},
        {"title":"5) Publish your site", "link":"/admin/publish/jobs"},
    ]
    return render_template("portal_quickstart.html", steps=steps)

@bp.get("/portal/tools")
def portal_tools():
    tools = [
        {"k":"Invoices", "v":"/invoices"},
        {"k":"Bookings", "v":"/book"},
        {"k":"Leads", "v":"/leads"},
        {"k":"Packages", "v":"/packages"},
        {"k":"Referrals", "v":"/referrals"},
        {"k":"Status", "v":"/status"},
    ]
    return render_template("portal_tools.html", tools=tools)
