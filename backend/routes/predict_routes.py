from flask import Blueprint, request, jsonify
from services.ml_service import predict_yield

predict_bp = Blueprint("predict_bp", __name__)

@predict_bp.route("/", methods=["POST"])
def predict():
    data = request.get_json()
    result = predict_yield(data)
    return jsonify(result)
