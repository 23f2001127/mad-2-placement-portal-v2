#Importing libraries and modules
from extensions import cache
import os
from flask import Blueprint, jsonify, request, current_app
from werkzeug.utils import secure_filename
from models import db, Student, Drive, User, Application
from datetime import datetime
from celery.result import AsyncResult
from tasks import export_student_csv

#Blueprint for Student dashboard
student_bp = Blueprint('student', __name__)

#Statistics for Student dashboard
@student_bp.route('/dashboard-data/<int:user_id>',methods=['GET'])
@cache.cached(timeout=120, query_string=True)
def get_dashboard_data(user_id):
    student=Student.query.filter_by(user_id=user_id).first_or_404()
    user=User.query.get(user_id)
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

#Applying to a placement drive
@student_bp.route('/apply/<int:drive_id>',methods=['POST'])
def apply_to_drive(drive_id):
    data=request.get_json()
    student=Student.query.get_or_404(data.get('student_id'))
    drive=Drive.query.get_or_404(drive_id)
    if student.cgpa < drive.cgpa_requirement or (student.experience or 0) < drive.experience_required:
        return jsonify({"message": "Sorry! You are ineligible to apply for this position since you do not meet the cgpa or experience criteria"}), 403
    if Application.query.filter_by(student_id=student.id, job_id=drive_id).first():
        return jsonify({"message": "You cannot apply again since you have already applied for this postion."}), 400
    new_app = Application(student_id=student.id, job_id=drive_id, status='applied', date_applied=datetime.utcnow().date())
    db.session.add(new_app)
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Successfully Applied."}), 201

#Uploading resume
@student_bp.route('/upload-resume/<int:student_id>',methods=['POST'])
def upload_resume(student_id): 
    if 'resume' not in request.files: 
        return jsonify({"message": "Not uploaded"}), 400
    file=request.files['resume']
    if file.filename=='': 
        return jsonify({"message": "Not Uploaded"}), 400
    filename=secure_filename(f"resume_student_{student_id}.pdf")
    filepath=os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    student=Student.query.get(student_id)
    student.resume=filename
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Successfully uploaded resume", "filename": filename}), 200

#Updating student profile details
@student_bp.route('/update-profile/<int:student_id>',methods=['PUT'])
def update_profile(student_id):
    data=request.get_json()
    s=Student.query.get_or_404(student_id)
    u=User.query.get(s.user_id)
    s.course=data.get('course')
    s.department=data.get('dept')
    s.cgpa=data.get('cgpa')
    s.skills=data.get('skills')
    s.experience=data.get('exp', 0)
    u.name=data.get('name')
    u.email=data.get('email')
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Profile updated!"}), 200

#Viewing applications by student
@student_bp.route('/my-applications/<int:student_id>',methods=['GET'])
@cache.cached(timeout=120, query_string=True)
def get_my_apps(student_id):
    apps=Application.query.filter_by(student_id=student_id).all()
    return jsonify([{
        "id": a.id,
        "job_title": a.drive.title,
        "company_name": a.drive.company.name,
        "status": a.status,
        "desc": a.drive.description,
        "salary": a.drive.salary,
        "skills": a.drive.skills_required,
        "feedback": a.feedback,
        "interview_schedule": a.interview_schedule.isoformat() if a.interview_schedule else None 
    } for a in apps]), 200

#Managing job offers
@student_bp.route('/offer-response/<int:app_id>',methods=['POST'])
def offer_response(app_id):
    data=request.get_json()
    app=Application.query.get_or_404(app_id)
    app.status='placed' if data.get('accept') else 'rejected'
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Response recorded"}), 200

#Exporting student application history to CSV
@student_bp.route('/export-csv/<int:student_id>',methods=['POST'])
def trigger_csv_export(student_id):
    filename=f"export_student_{student_id}.csv"
    filepath=os.path.join(current_app.config['CSV_FOLDER'], filename)
    task=export_student_csv.delay(student_id, filepath)
    return jsonify({
        "message": "Exporting. You will be notified when done.", 
        "task_id": task.id
    }), 202

#Checking export status
@student_bp.route('/export-status/<task_id>',methods=['GET'])
def get_export_status(task_id):
    task_result=AsyncResult(task_id)
    if task_result.state=='SUCCESS':
        return jsonify({"status": "completed", "message": task_result.result}), 200
    elif task_result.state=='FAILURE':
        return jsonify({"status": "failed"}), 500
    else:
        return jsonify({"status": "pending"}), 202

