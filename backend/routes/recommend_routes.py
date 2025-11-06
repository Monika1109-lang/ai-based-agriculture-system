from flask import Blueprint, request, jsonify
from services.recommender_services import get_recommendations

recommend_bp = Blueprint("recommend_bp", __name__)

@recommend_bp.route("/", methods=["POST"])
def recommend():
    data = request.get_json()
    result = get_recommendations(data)
    return jsonify(result)
