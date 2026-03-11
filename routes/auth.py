#Importing libraries and modules
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash, generate_password_hash
import jwt
import datetime
from models import db
from models.user import User
from models.student import Student
from models.company import Company

#Blueprint for authentication routes
auth_bp = Blueprint('auth', __name__)

#Role-based user login route with JWT token
@auth_bp.route('/login',methods=['POST'])
def login():
    data=request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"message": "Please enter the fields correctly"}), 400
    user = User.query.filter_by(username=data.get('username')).first()
    if not user or not check_password_hash(user.password, data.get('password')):
        return jsonify({"message": "Invalid username or password"}), 401
    if not user.active:
        return jsonify({"message": "Account is blacklisted. Please contact admin."}), 403 
    if user.role=='company':
        company_profile=Company.query.filter_by(user_id=user.id).first()
        if company_profile and company_profile.status != 'approved':
            return jsonify({"message": "Admin approval pending. Please wait."}), 403 
    token=jwt.encode({
        'sub': user.id, 
        'role': user.role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")
    return jsonify({
        "token": token,
        "role": user.role,
        "message": "Login successful"
    }), 200

#Student Registration
@auth_bp.route('/register/student',methods=['POST'])
def register_student():
    data=request.get_json()
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({"message": "Username already exists"}), 400
    hashed_pw=generate_password_hash(data.get('password'))
    new_user=User(
        name=data.get('name'),
        email=data.get('email'),
        username=data.get('username'),
        password=hashed_pw,
        role='student'
    )
    db.session.add(new_user)
    db.session.flush()
    new_student=Student(
        user_id=new_user.id,
        course=data.get('course'),
        department=data.get('department'),
        graduation_year=data.get('graduation_year'),
        cgpa=data.get('cgpa'),
        skills=data.get('skills'),
        experience=0
    )
    db.session.add(new_student)
    db.session.commit()
    return jsonify({"message": "Registration successful. You can now login."}), 201

#Company Registration
@auth_bp.route('/register/company',methods=['POST'])
def register_company():
    data=request.get_json()
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({"message": "Username already exists"}), 400
    hashed_pw = generate_password_hash(data.get('password'))
    new_user=User(
        name=data.get('name'),
        email=data.get('email'),
        username=data.get('username'),
        password=hashed_pw,
        role='company'
    )
    db.session.add(new_user)
    db.session.flush()
    new_company=Company(
        user_id=new_user.id,
        name=data.get('name'),
        industry=data.get('industry'),
        location=data.get('location'),
        status='pending' 
    )
    db.session.add(new_company)
    db.session.commit()
    return jsonify({"message": "Registration successful. Please wait for admin approval."}), 201

