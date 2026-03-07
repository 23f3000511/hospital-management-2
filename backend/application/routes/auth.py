from flask import Blueprint, request, jsonify, make_response, send_from_directory
from flask_jwt_extended import jwt_required, current_user, create_access_token
from functools import wraps
from datetime import datetime, date, time
from application.models import *
from application.database import db
from application.caching import cache
from celery.result import AsyncResult
from application.tasks import export_treatment_csv, daily_reminder, monthly_report
from werkzeug.security import check_password_hash, generate_password_hash
from application.security import role_required
import os

bp_app = Blueprint('auth', __name__, url_prefix='/api')

@bp_app.route("/")
def home():
    return jsonify({"message": "Welcome to Hospital Management System API!"})

# User Registration
@bp_app.route('/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    full_name = data.get('full_name')
    gender = data.get('gender')
    age = data.get('age')
    phone = data.get('phone')
    address = data.get('address', '')
    role = data.get('role', 'patient')  # default role is patient

    if role == 'doctor':
        return make_response(jsonify({"message": "Doctor registration is not allowed. Please contact an admin."}), 403)

    if not all([email, password, full_name, phone]):
        return make_response(jsonify({"message": "Missing required fields"}), 400)

    user = User.query.filter_by(email=email).one_or_none()
    if user:
        return make_response(jsonify({"message": "User already exists with this email"}), 409)

    new_user = User(
        email=email,
        password=generate_password_hash(password),
        full_name=full_name,
        gender=gender,
        age=age,
        phone=phone,
        address=address,
        role=role
    )

    db.session.add(new_user)
    db.session.commit()
    
    return make_response(jsonify({"message": "User registered successfully"}), 201)

# User Login
@bp_app.route('/login', methods=['POST'])
def login():
    email = request.json.get('email')
    password = request.json.get('password')

    user = User.query.filter_by(email=email).one_or_none()

    if not user or not check_password_hash(user.password, password):
        return make_response(jsonify({"message": "Invalid credentials"}), 401)

    access_token = create_access_token(identity=user)
    return make_response(jsonify({
        "message": "Login successful",
        "user_role": user.role,
        "user_id": user.id,
        "user_name": user.full_name,
        "access_token": access_token
    }), 200)