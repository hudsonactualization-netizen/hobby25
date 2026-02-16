
# ADD THIS IMPORT IN core_v2/app_v2.py
from .modules.revenue.routes import bp as revenue_bp
app.register_blueprint(revenue_bp)
