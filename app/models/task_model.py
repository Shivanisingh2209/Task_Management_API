import re
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime, timezone


class TaskModel:

    def __init__(self, db):
        self.collection = db["tasks"]

    def create_task(self, user_id, title, description, priority):

        now = datetime.now(timezone.utc)

        task = {
            "user_id": user_id,
            "title": title,
            "description": description,
            "status": "Pending",
            "priority": priority,
            "created_at": now,
            "updated_at": now
        }

        result = self.collection.insert_one(task)

        return str(result.inserted_id)

    def get_user_tasks(self, user_id):
        tasks = self.collection.find({
            "user_id": user_id
        })

        task_list = []

        for task in tasks:
            task_list.append({
                "id": str(task["_id"]),
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "priority": task["priority"],
                "created_at": task["created_at"].isoformat(),
                "updated_at": task["updated_at"].isoformat()
            })

        return task_list

    def update_task(self, task_id, user_id, update_data):

        try:
            result = self.collection.update_one(
                {
                    "_id": ObjectId(task_id),
                    "user_id": user_id
                },
                {
                    "$set": {
                        **update_data,
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )
    
            return result.matched_count
    
        except InvalidId:
            return 0

    def delete_task(self, task_id, user_id):
        try:
            result = self.collection.delete_one({
                "_id": ObjectId(task_id),
                "user_id": user_id
            })

            return result.deleted_count

        except InvalidId:
            return 0

    def get_filtered_tasks(self, user_id, search=None, status=None, priority=None):
        query = {
            "user_id": user_id
        }

        if search:
            query["title"] = {
                "$regex": re.escape(search),
                "$options": "i"
            }

        if status:
            query["status"] = status

        if priority:
            query["priority"] = priority

        tasks = self.collection.find(query)

        task_list = []

        for task in tasks:
            task_list.append({
                "id": str(task["_id"]),
                "title": task.get("title", ""),
                "description": task.get("description", ""),
                "status": task.get("status", "Pending"),
                "priority": task.get("priority", "Medium"),
                "created_at": task["created_at"].isoformat() if task.get("created_at") else None,
                "updated_at": task["updated_at"].isoformat() if task.get("updated_at") else None
            })

        return task_list