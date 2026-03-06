from flask import Blueprint, jsonify
from backend.analytics.daily_analysis import get_daily_utilization
from backend.analytics.monthly_analysis import get_monthly_utilization
from backend.analytics.future_analysis import get_future_analysis

analytics_bp = Blueprint('analytics_bp', __name__)

@analytics_bp.route('/daily', methods=['GET'])
def daily():
    return jsonify(get_daily_utilization())

@analytics_bp.route('/monthly', methods=['GET'])
def monthly():
    return jsonify(get_monthly_utilization())

@analytics_bp.route('/future', methods=['GET'])
def future():
    return jsonify(get_future_analysis())
