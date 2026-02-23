from flask import jsonify, make_response
from flask_jwt_extended import JWTManager, jwt_required, current_user
from functools import wraps
from application.models import User

jwt = JWTManager()

@jwt.user_identity_loader
def load(user):
    return user.email

@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    identity = jwt_data["sub"]
    return User.query.filter_by(email=identity).one_or_none()


# Role-based access control decorator
def role_required(required_role):
    def wrapper(fn):
        @wraps(fn)
        @jwt_required()
        def decorator(*args, **kwargs):
            if current_user.role != required_role:
                return make_response(jsonify({"error": "Access denied, you are not authorized"}), 403)
            return fn(*args, **kwargs)
        return decorator
    return wrapper