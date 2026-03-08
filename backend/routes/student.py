from flask import Blueprint, jsonify, request
from models import db
from models.student import Student
from models.drive import Drive
from models.user import User
from models.application import Application
from datetime import datetime

student_bp = Blueprint('student', __name__)

# --- GET STUDENT DASHBOARD DATA (Requirements 1, 2) ---
@student_bp.route('/dashboard-data/<int:user_id>', methods=['GET'])
def get_dashboard_data(user_id):
    student = Student.query.filter_by(user_id=user_id).first_or_404()
    user = User.query.get(user_id)
    
    # Calculation of stats for Requirement 2
    active_drives = Drive.query.filter_by(status='approved').count()
    applied_count = Application.query.filter_by(student_id=student.id).count()
    
    return jsonify({
        "student_id": student.id,
        "name": user.name,
        "stats": {
            "active_drives": active_drives,
            "applied_jobs": applied_count
        },
        "profile": {
            "course": student.course,
            "department": student.department,
            "cgpa": student.cgpa,
            "skills": student.skills
        }
    }), 200

# --- APPLY TO A DRIVE (Requirement 4) ---
@student_bp.route('/apply/<int:drive_id>', methods=['POST'])
def apply_to_drive(drive_id):
    data = request.get_json()
    student_id = data.get('student_id')
    
    # Logic to prevent double-applying
    existing = Application.query.filter_by(student_id=student_id, job_id=drive_id).first()
    if existing:
        return jsonify({"message": "You have already applied to this drive."}), 400

    new_app = Application(
        student_id=student_id,
        job_id=drive_id,
        date_applied=datetime.utcnow().date(),
        status='applied'
    )
    
    db.session.add(new_app)
    db.session.commit()
    return jsonify({"message": "Application submitted successfully!"}), 201

# --- VIEW APPLICATION STATUS (Requirement 5) ---
@student_bp.route('/my-applications/<int:student_id>', methods=['GET'])
def get_my_applications(student_id):
    apps = Application.query.filter_by(student_id=student_id).all()
    app_list = []
    for a in apps:
        app_list.append({
            "id": a.id,
            "job_title": a.drive.title,
            "company_name": a.drive.company.name,
            "status": a.status,
            "feedback": a.feedback,
            "interview_schedule": a.interview_schedule,
            "offer_letter": a.offer_letter_path
        })
    return jsonify(app_list), 200

# --- UPDATE PROFILE (Requirement 6) ---
@student_bp.route('/update-profile/<int:student_id>', methods=['PUT'])
def update_profile(student_id):
    data = request.get_json()
    student = Student.query.get_or_404(student_id)
    
    student.course = data.get('course', student.course)
    student.department = data.get('department', student.department)
    student.cgpa = data.get('cgpa', student.cgpa)
    student.skills = data.get('skills', student.skills)
    
    db.session.commit()
    return jsonify({"message": "Profile updated successfully!"}), 200