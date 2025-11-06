from flask import Blueprint, request, jsonify

from services.planning_service import estimate_profitability, generate_fertilizer_plan


analytics_bp = Blueprint("analytics_bp", __name__)


@analytics_bp.route("/profitability/", methods=["POST"])
def profitability():
    data = request.get_json(silent=True) or {}
    result = estimate_profitability(data)
    return jsonify(result)


@analytics_bp.route("/fertilizer-plan/", methods=["POST"])
def fertilizer_plan():
    data = request.get_json(silent=True) or {}
    result = generate_fertilizer_plan(data)
    return jsonify(result)


