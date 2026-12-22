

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