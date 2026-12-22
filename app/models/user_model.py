from werkzeug.security import generate_password_hash, check_password_hash

class UserModel:
    def __init__(self, db):
        self.collection = db["users"]

        self.collection.create_index("email", unique=True)

    def create_user(self, name, email, password):

        hashed_password = generate_password_hash(password)

        user = {
            "name": name,
            "email": email,
            "password": hashed_password
        }

        result = self.collection.insert_one(user)

        return str(result.inserted_id)

    def find_by_email(self, email):
        return self.collection.find_one({
            "email": email
        })