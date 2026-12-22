

import datetime
from time import timezone


class TaskModel:

    def __init__(self, db):
        self.collection = db["tasks"]

    def create_task(self, user_id, title, description, priority):

        task = {
            "user_id": user_id,
            "title": title,
            "description": description,
            "status": "Pending",
            "priority": priority,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }

        result = self.collection.insert_one(task)

        return str(result.inserted_id)