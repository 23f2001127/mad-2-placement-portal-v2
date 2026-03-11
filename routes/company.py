#Importing libraries and modules
from extensions import cache
from flask import Blueprint, jsonify, request, current_app
from models import db, Company, Drive, Application, Student
from datetime import datetime
import os
from celery.result import AsyncResult
from tasks import export_company_csv

#Blueprint for Company dashboard
company_bp=Blueprint('company', __name__)

#Statistics for Company dashboard
@company_bp.route('/dashboard-data/<int:user_id>',methods=['GET'])
@cache.cached(timeout=120, query_string=True) 
def get_dashboard_data(user_id):
    company=Company.query.filter_by(user_id=user_id).first_or_404()
    drives=Drive.query.filter_by(company_id=company.id).all()
    drive_ids=[d.id for d in drives]
    return jsonify({
        "company_id": company.id, "name": company.name, "status": company.status,
        "stats": {
            "job_postings": len(drives),
            "applications": Application.query.filter(Application.job_id.in_(drive_ids)).count(),
            "shortlisted": Application.query.filter(Application.job_id.in_(drive_ids), Application.status == 'shortlisted').count(),
            "placed": Application.query.filter(Application.job_id.in_(drive_ids), Application.status == 'placed').count()
        }
    }), 200

#Posting new placement drive 
@company_bp.route('/create-drive',methods=['POST'])
def create_drive():
    data=request.get_json()
    deadline_date=datetime.strptime(data['deadline'], '%Y-%m-%d').date()
    new_drive=Drive(
        company_id=data['company_id'], title=data['title'], salary=data['salary'],
        cgpa_requirement=data['cgpa_requirement'], experience_required=data.get('experience', 0),
        skills_required=data['skills'], deadline=deadline_date,
        description=data.get('description', ''), status='pending'
    )
    db.session.add(new_drive)
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Drive posted successfully!"}), 201

#Managing placement drives
@company_bp.route('/my-drives/<int:company_id>', methods=['GET'])
@cache.cached(timeout=120, query_string=True)
def get_my_drives(company_id):
    drives=Drive.query.filter_by(company_id=company_id).all()
    return jsonify([{
        "id": d.id, 
        "title": d.title, 
        "status": d.status, 
        "deadline": d.deadline.isoformat() if d.deadline else None,
        "applicants_count": len(d.all_applications)
    } for d in drives]), 200

#Managing applications for a drive
@company_bp.route('/drive-applicants/<int:drive_id>',methods=['GET'])
@cache.cached(timeout=120, query_string=True)
def get_drive_applicants(drive_id): 
    apps=Application.query.filter_by(job_id=drive_id).all()
    return jsonify([{
        "id": a.id, "name": a.student.user.name, "cgpa": a.student.cgpa, 
        "exp": a.student.experience, "resume": a.student.resume,
        "skills": a.student.skills, "status": a.status, "email": a.student.user.email,
        "interview_schedule": a.interview_schedule.isoformat() if a.interview_schedule else None
    } for a in apps]), 200

#Managing application status and interview scheduling
@company_bp.route('/application/action/<int:app_id>',methods=['POST'])
def application_action(app_id):
    data=request.get_json()
    app=Application.query.get_or_404(app_id)
    app.status=data.get('status')
    if 'feedback' in data: 
        app.feedback=data['feedback']
    if 'schedule' in data and data['schedule']:
        try:
            app.interview_schedule=datetime.strptime(data['schedule'], '%Y-%m-%d').date()
        except ValueError:
            app.interview_schedule=None 
    else:
        app.interview_schedule=None
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Status updated"}), 200

#Closing a drive
@company_bp.route('/drive/close/<int:drive_id>',methods=['POST'])
def close_drive(drive_id):
    drive=Drive.query.get_or_404(drive_id)
    drive.status='closed'
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Drive closed"}), 200

#Exporting placement drive history to CSV
@company_bp.route('/export-csv/<int:company_id>',methods=['POST'])
def trigger_company_export(company_id):
    filename=f"export_company_{company_id}.csv"
    filepath=os.path.join(current_app.config['CSV_FOLDER'], filename)
    task=export_company_csv.delay(company_id, filepath)
    return jsonify({
        "message": "Exporting. You will be notified when done.", 
        "task_id": task.id
    }), 202

#Checking export status
@company_bp.route('/export-status/<task_id>',methods=['GET'])
def get_company_export_status(task_id):
    task_result=AsyncResult(task_id)
    if task_result.state=='SUCCESS':
        return jsonify({"status": "completed"}), 200
    elif task_result.state=='FAILURE':
        return jsonify({"status": "failed"}), 500
    else:
        return jsonify({"status": "pending"}), 202

