import os
from flask import Blueprint, jsonify, request, current_app
from werkzeug.utils import secure_filename
from models import db, Student, Drive, User, Application
from datetime import datetime

student_bp = Blueprint('student', __name__)

@student_bp.route('/dashboard-data/<int:user_id>', methods=['GET'])
def get_dashboard_data(user_id):
    student = Student.query.filter_by(user_id=user_id).first_or_404()
    user = User.query.get(user_id)
    return jsonify({
        "student_id": student.id, "name": user.name, "email": user.email,
        "stats": {
            "active_drives": Drive.query.filter_by(status='approved').count(),
            "applied_jobs": Application.query.filter_by(student_id=student.id).count()
        },
        "profile": {
            "course": student.course, "dept": student.department, "cgpa": student.cgpa,
            "skills": student.skills, "exp": student.experience or 0, "resume": student.resume or ""
        }
    }), 200

@student_bp.route('/apply/<int:drive_id>', methods=['POST'])
def apply_to_drive(drive_id):
    data = request.get_json()
    student = Student.query.get_or_404(data.get('student_id'))
    drive = Drive.query.get_or_404(drive_id)
    
    if student.cgpa < drive.cgpa_requirement or (student.experience or 0) < drive.experience_required:
        return jsonify({"message": "Ineligible: You do not meet the CGPA or Experience requirements."}), 403
    
    if Application.query.filter_by(student_id=student.id, job_id=drive_id).first():
        return jsonify({"message": "Already applied."}), 400
        
    new_app = Application(student_id=student.id, job_id=drive_id, status='applied', date_applied=datetime.utcnow().date())
    db.session.add(new_app)
    db.session.commit()
    return jsonify({"message": "Application successful!"}), 201

@student_bp.route('/upload-resume/<int:student_id>', methods=['POST'])
def upload_resume(student_id): # Requirement 11
    if 'resume' not in request.files: 
        return jsonify({"message": "No file"}), 400
    file = request.files['resume']
    if file.filename == '': 
        return jsonify({"message": "No file selected"}), 400
        
    filename = secure_filename(f"resume_student_{student_id}.pdf")
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    student = Student.query.get(student_id)
    student.resume = filename
    db.session.commit()
    return jsonify({"message": "Resume uploaded successfully", "filename": filename}), 200

@student_bp.route('/update-profile/<int:student_id>', methods=['PUT'])
def update_profile(student_id):
    data = request.get_json()
    s = Student.query.get_or_404(student_id)
    u = User.query.get(s.user_id)
    s.course = data.get('course')
    s.department = data.get('dept')
    s.cgpa = data.get('cgpa')
    s.skills = data.get('skills')
    s.experience = data.get('exp', 0)
    u.name = data.get('name')
    u.email = data.get('email')
    db.session.commit()
    return jsonify({"message": "Profile updated!"}), 200

@student_bp.route('/my-applications/<int:student_id>', methods=['GET'])
def get_my_apps(student_id):
    apps = Application.query.filter_by(student_id=student_id).all()
    return jsonify([{
        "id": a.id,
        "job_title": a.drive.title,
        "company_name": a.drive.company.name,
        "status": a.status,
        "desc": a.drive.description,
        "salary": a.drive.salary,
        "skills": a.drive.skills_required,
        "feedback": a.feedback,
        # Safely handle the Date or None
        "interview_schedule": a.interview_schedule.isoformat() if a.interview_schedule else None 
    } for a in apps]), 200

@student_bp.route('/offer-response/<int:app_id>', methods=['POST'])
def offer_response(app_id):
    data = request.get_json()
    app = Application.query.get_or_404(app_id)
    app.status = 'placed' if data.get('accept') else 'rejected'
    db.session.commit()
    return jsonify({"message": "Response recorded"}), 200

from celery.result import AsyncResult
from tasks import export_student_csv

@student_bp.route('/export-csv/<int:student_id>', methods=['POST'])
def trigger_csv_export(student_id):
    # Define where the file will be saved
    filename = f"export_student_{student_id}.csv"
    filepath = os.path.join(current_app.config['CSV_FOLDER'], filename)
    
    # .delay() is the Celery magic command. It sends the job to Redis in the background!
    task = export_student_csv.delay(student_id, filepath)
    
    return jsonify({
        "message": "Export started! You will be alerted when it's ready.", 
        "task_id": task.id
    }), 202

@student_bp.route('/export-status/<task_id>', methods=['GET'])
def get_export_status(task_id):
    # Ask Celery for the status of this specific task
    task_result = AsyncResult(task_id)
    
    if task_result.state == 'SUCCESS':
        return jsonify({"status": "completed", "message": task_result.result}), 200
    elif task_result.state == 'FAILURE':
        return jsonify({"status": "failed"}), 500
    else:
        return jsonify({"status": "pending"}), 202