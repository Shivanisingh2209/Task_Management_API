from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.task_model import TaskModel
from app.models import task_model

task_bp = Blueprint(
    "tasks",
    __name__,
    url_prefix="/api/tasks"
)

def init_task_routes(db):

    task_model = TaskModel(db)

    @task_bp.route("/", methods=["POST"])
    @jwt_required()
    def create_task():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "message": "Invalid JSON body"
            }), 400

        title = data.get("title")
        description = data.get("description", "")
        priority = data.get("priority", "Medium")

        if not isinstance(title, str) or not title.strip():
            return jsonify({
                "message": "Task title is required"
            }), 400

        if not isinstance(description, str):
            return jsonify({
                "message": "Description must be a String."
            }), 400

        if not isinstance(priority, str) or priority not in [
            "Low", "Medium", "High"
        ]:
            return jsonify({
                "message": "Priority must be Low, Medium or High"
            }), 400

        user_id = get_jwt_identity()

        task_id = task_model.create_task(
            user_id,
            title.strip(),
            description.strip(),
            priority
        )

        return jsonify({
            "message": "Task created successfully",
            "task_id": task_id
        }), 201

    @task_bp.route("/", methods=["GET"])
    @jwt_required()
    
    def get_tasks():
    
        user_id = get_jwt_identity()
    
        tasks = task_model.get_user_tasks(user_id)
    
        return jsonify({
            "message": "Tasks fetched successfully",
            "total_tasks": len(tasks),
            "tasks": tasks
        }), 200

    return task_bp
