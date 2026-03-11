#Importing libraries and modules
from extensions import cache
from flask import Blueprint,jsonify,request
from models import db
from models.user import User
from models.student import Student
from models.company import Company
from models.drive import Drive
from models.application import Application

#Blueprint for Admin routes
admin_bp=Blueprint('admin',__name__)

#Statistics for Admin Dashboard
@admin_bp.route('/stats',methods=['GET'])
@cache.cached(timeout=120)
def get_stats():
    return jsonify({
        "total_students": Student.query.count(),
        "total_companies": Company.query.count(),
        "total_drives": Drive.query.count(),
        "total_applications": Application.query.count()
    }),200

#Managing Companies
@admin_bp.route('/companies',methods=['GET'])
@cache.cached(timeout=120)
def get_companies():
    all_companies=db.session.query(Company, User).join(User, Company.user_id == User.id).all()
    pending,approved,blacklisted=[],[],[]
    for company, user in all_companies:
        data={
            "id": company.id, "name": company.name, "username": user.username,
            "email": user.email, "industry": company.industry, "location": company.location,
            "status": company.status, "active": user.active,
            "drive_count": len(company.drives)
        }
        if not user.active: 
            blacklisted.append(data)
        elif company.status=='pending': 
            pending.append(data)
        else: 
            approved.append(data)
    return jsonify({"pending": pending, "approved": approved, "blacklisted": blacklisted}), 200

#Managing Drives
@admin_bp.route('/drives',methods=['GET'])
@cache.cached(timeout=120) 
def get_drives():
    all_drives=Drive.query.all()
    pending,active,past=[],[],[]
    for d in all_drives:
        data={
            "id": d.id, "company_name": d.company.name, "title": d.title,
            "salary": d.salary, "cgpa": d.cgpa_requirement, "deadline": str(d.deadline),
            "status": d.status, "desc": d.description, "exp": d.experience_required,
            "skills": d.skills_required
        }
        if d.status=='pending': 
            pending.append(data) 
        elif d.status=='approved': 
            active.append(data)
        else: 
            past.append(data)
    return jsonify({"pending": pending, "approved": active, "blacklisted": past}), 200

#Managing Students
@admin_bp.route('/students',methods=['GET'])
@cache.cached(timeout=120)
def get_students():
    students=db.session.query(Student, User).join(User, Student.user_id == User.id).all()
    return jsonify([{
        "id": s.id, "name": u.name, "email": u.email, "course": s.course,
        "dept": s.department, "cgpa": s.cgpa, "active": u.active,
        "skills": s.skills, "exp": s.experience, "resume": s.resume
    } for s, u in students]), 200

#Student Application History
@admin_bp.route('/student/history/<int:student_id>', methods=['GET'])
def get_student_history(student_id): 
    apps=Application.query.filter_by(student_id=student_id).all()
    return jsonify([{
        "title": a.drive.title, "company": a.drive.company.name, 
        "status": a.status, "date": str(a.date_applied)
    } for a in apps]), 200

#Managing Applications
@admin_bp.route('/applications',methods=['GET'])
@cache.cached(timeout=120)
def get_all_applications():
    apps=Application.query.all()
    return jsonify([{
        "id": a.id, "student": a.student.user.name, "company": a.drive.company.name,
        "role": a.drive.title, "status": a.status
    } for a in apps]), 200

#Application Cancellation by Admin
@admin_bp.route('/application/cancel/<int:app_id>',methods=['POST'])
def cancel_application(app_id): 
    app=Application.query.get_or_404(app_id)
    app.status='cancelled by admin'
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Application cancelled globally"}), 200

#Company Status Management
@admin_bp.route('/company/action/<int:company_id>',methods=['POST'])
def company_action(company_id):
    data=request.get_json()
    action,company=data.get('action'),Company.query.get_or_404(company_id)
    user=User.query.get(company.user_id)
    if action=='approve': 
        company.status='approved' 
        user.active=True
    elif action=='reject': 
        db.session.delete(company); 
        db.session.delete(user)
    elif action=='blacklist': 
        user.active=False
    elif action=='activate': 
        user.active=True 
        company.status='approved'
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Success"}), 200

#Drive Status Management
@admin_bp.route('/drive/action/<int:drive_id>',methods=['POST'])
def admin_drive_action(drive_id):
    data=request.get_json()
    action,drive=data.get('action'),Drive.query.get_or_404(drive_id)
    if action=='approve': 
        drive.status='approved'
    elif action=='reject': 
        db.session.delete(drive)
    elif action=='blacklist': 
        drive.status='closed'
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Success"}), 200

#Student Status Management
@admin_bp.route('/student/action/<int:student_id>',methods=['POST'])
def student_action(student_id):
    data=request.get_json()
    action=data.get('action')
    student=Student.query.get_or_404(student_id)
    user=User.query.get(student.user_id)
    user.active=(action=='activate')
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Success"}), 200

