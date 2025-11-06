from flask import Flask
from routes.predict_routes import predict_bp
from routes.recommend_routes import recommend_bp
from routes.analytics_routes import analytics_bp
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Register blueprint
app.register_blueprint(predict_bp, url_prefix="/predict")
app.register_blueprint(recommend_bp, url_prefix="/recommend")
app.register_blueprint(analytics_bp, url_prefix="")

if __name__ == "__main__":
    app.run(debug=True)
