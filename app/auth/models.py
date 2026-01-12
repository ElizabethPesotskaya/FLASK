from flask_login import UserMixin


class User(UserMixin):
    def __init__(self, id, user_name, password):
        self.id = id
        self.user_name = user_name
        self.password = password
