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

        search = request.args.get("search")
        status = request.args.get("status")
        priority = request.args.get("priority")

        page = request.args.get("page", default=1, type=int)
        per_page = request.args.get("per_page", default=10, type=int)

        sort_by = request.args.get("sort_by", "created_at")
        sort_order = request.args.get("sort_order", "desc")

        if page < 1:
            return jsonify({
                "message": "Page must be at least 1"
            }), 400

        if per_page < 1 or per_page > 100:
            return jsonify({
                "message": "per_page must be between 1 and 100"
            }), 400

        allowed_status = ["Pending", "In Progress", "Completed"]

        if status and status not in allowed_status:
            return jsonify({
                "message": "Invalid status"
            }), 400

        allowed_priority = ["Low", "Medium", "High"]

        if priority and priority not in allowed_priority:
            return jsonify({
                "message": "Invalid Priority"
            }), 400

        allowed_sort_fields = ["created_at", "title"]

        if sort_by not in allowed_sort_fields:
            return jsonify({
                "message": "Invalid sorting field"
            }), 400

        if sort_order not in ["asc", "desc"]:
            return jsonify({
                "message": "Sort order must be asc or desc"
            }), 400
    
        result = task_model.get_filtered_tasks(
            user_id=user_id,
            search=search,
            status=status,
            priority=priority,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order
        )

        total_tasks = result["total_tasks"]

        total_pages = (
            (total_tasks + per_page -1)
        )

        return jsonify({
            "message": "Tasks fetched successfully",
            "pagination": {
                "current_page": page,
                "per_page": per_page,
                "total_tasks": total_tasks,
                "total_pages": total_pages
            },
            "tasks": result["tasks"]
        }), 200

    @task_bp.route("<task_id>", methods=["PUT"])
    @jwt_required()
    def update_task(task_id):
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not data:
            return jsonify({"message": "Invalid or empty json"}), 400

        allowed_fields = ["title", "description", "status", "priority"]

        update_data = {}

        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]

            if not update_data:
                return jsonify({"message": "No valid fields provided"}), 400

            if "title" in update_data:
                if not isinstance(update_data["title"], str) or not update_data["title"].strip():
                    return jsonify({"message": "Title cannot be empty"}), 400
                update_data["title"] = update_data["title"].strip()

            if "description" in update_data:
                if not isinstance(update_data["description"], str) or not update_data["title"].strip():
                    return jsonify({"message": "Description must be a string"}), 400

            if "status" in update_data:
                if update_data["status"] not in ["Pending", "In Progress", "Completed"]:
                    return jsonify({"message": "Invalid task status"}), 400

            if "priority" in update_data:
                if update_data["priority"] not in ["Low", "Medium", "High"]:
                    return jsonify({"message": "Invalid priority"}), 400

        user_id = get_jwt_identity()

        matched_count = task_model.update_task(
            task_id,
            user_id,
            update_data
        )

        if matched_count == 0:
            return jsonify({"message": "Task not found"}), 404

        return jsonify({
            "message": "Task updated successfully"
        }), 200

    @task_bp.route("/<task_id>", methods = ["DELETE"])
    @jwt_required()
    def delete_task(task_id):

        user_id = get_jwt_identity()
        deleted_count = task_model.delete_task(
            task_id,
            user_id
        )

        if deleted_count == 0:
            return jsonify({
                "message": "Task not found"
            }), 404

        return jsonify({
            "message": "Task deleted successfully"
        }), 200

    return task_bp
