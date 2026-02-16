# Part 58 Insights Engine — PART58-20260213-c5ec2bdb

from datetime import datetime
import random

def generate_insights(metrics: dict):
    insights = []

    if metrics.get("leads", 0) < 5:
        insights.append("Your lead flow is low. Activate outreach automation.")

    if metrics.get("invoices", 0) == 0:
        insights.append("You have not created invoices yet. Monetization opportunity detected.")

    if metrics.get("bookings", 0) > 10:
        insights.append("High booking volume detected. Consider upgrading to Pro plan.")

    if metrics.get("trial_status") == "expired":
        insights.append("Your trial has expired. Upgrade to restore full functionality.")

    if not insights:
        insights.append("Your business system is operating efficiently. Keep optimizing.")

    return insights
