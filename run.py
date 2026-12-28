from flask import Flask, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from flask_jwt_extended import JWTManager
from app.routes.auth_routes import init_auth_routes
from app.routes.task_routes import init_task_routes

from config import Config

app = Flask(__name__)

app.config.from_object(Config)

mongo_client = MongoClient(
    app.config["MONGO_URI"],
    serverSelectionTimeoutMS=5000
)

db = mongo_client[app.config["MONGO_DB"]]

auth_bp = init_auth_routes(db)
app.register_blueprint(auth_bp)

task_bp = init_task_routes(db)
app.register_blueprint(task_bp)

jwt = JWTManager(app)


@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Task Management API",
        "status": "success"
    })

@app.route("/api/health")

def health(): 
    try:
        mongo_client.admin.command("ping")

        return jsonify({
            "status": "healthy",
            "database": "MongoDB connected successfully",
        }), 200

    except PyMongoError:
        return jsonify({
            "status": "error",
            "database": "MongoDB connection failed",
        }), 503


if __name__ == "__main__":
    app.run(
        debug=True, 
        use_reloader=False,
        port=5000
    )