from flask import Blueprint, jsonify, request
from models import db
from models.user import User
from models.student import Student
from models.company import Company
from models.drive import Drive # Importing your existing Drive model

admin_bp = Blueprint('admin', __name__)

# --- STATS API ---
@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    stats = {
        "total_students": Student.query.count(),
        "total_companies": Company.query.count(),
        "total_drives": Drive.query.count(),
        "total_applications": 0 # Placeholder for Milestone 4
    }
    return jsonify(stats), 200

# --- COMPANY MANAGEMENT API ---
@admin_bp.route('/companies', methods=['GET'])
def get_companies():
    # Join Company and User to get all necessary details for searching/display
    all_companies = db.session.query(Company, User).join(User, Company.user_id == User.id).all()
    pending, approved, blacklisted = [], [], []

    for company, user in all_companies:
        company_data = {
            "id": company.id,
            "name": company.name,
            "username": user.username,
            "email": user.email,
            "industry": company.industry,
            "location": company.location,
            "status": company.status,
            "active": user.active,
            "drive_count": len(company.drives) if hasattr(company, 'drives') else 0
        }
        
        # Logic for the 3 Lists
        if company.status == 'pending':
            pending.append(company_data)
        elif not user.active:
            blacklisted.append(company_data)
        elif company.status == 'approved':
            approved.append(company_data)

    return jsonify({"pending": pending, "approved": approved, "blacklisted": blacklisted}), 200

# --- PLACEMENT DRIVE MANAGEMENT API ---
@admin_bp.route('/drives', methods=['GET'])
def get_drives():
    all_drives = Drive.query.all()
    pending, approved, blacklisted = [], [], []

    for d in all_drives:
        drive_data = {
            "id": d.id,
            "company_name": d.company.name if d.company else "Unknown",
            "title": d.title,
            "salary": d.salary,
            "cgpa": d.cgpa_requirement,
            "deadline": str(d.deadline),
            "status": d.status
        }
        if d.status == 'pending': pending.append(drive_data)
        elif d.status == 'blacklisted' or d.status == 'closed': blacklisted.append(drive_data)
        elif d.status == 'approved': approved.append(drive_data)

    return jsonify({"pending": pending, "approved": approved, "blacklisted": blacklisted}), 200

# --- STUDENT MANAGEMENT API ---
@admin_bp.route('/students', methods=['GET'])
def get_students():
    students = db.session.query(Student, User).join(User, Student.user_id == User.id).all()
    student_list = []
    for s, u in students:
        student_list.append({
            "id": s.id, "name": u.name, "email": u.email, "course": s.course,
            "dept": s.department, "cgpa": s.cgpa, "active": u.active
        })
    return jsonify(student_list), 200

# --- ACTIONS ---
@admin_bp.route('/company/action/<int:company_id>', methods=['POST'])
def company_action(company_id):
    data = request.get_json()
    action, company = data.get('action'), Company.query.get_or_404(company_id)
    user = User.query.get(company.user_id)
    if action == 'approve': company.status, user.active = 'approved', True
    elif action == 'reject': db.session.delete(company); db.session.delete(user)
    elif action == 'blacklist': user.active = False
    elif action == 'activate': user.active, company.status = True, 'approved'
    db.session.commit()
    return jsonify({"message": "Success"}), 200

@admin_bp.route('/drive/action/<int:drive_id>', methods=['POST'])
def drive_action(drive_id):
    data = request.get_json()
    action, drive = data.get('action'), Drive.query.get_or_404(drive_id)
    if action == 'approve': drive.status = 'approved'
    elif action == 'reject': db.session.delete(drive)
    elif action == 'blacklist': drive.status = 'blacklisted'
    db.session.commit()
    return jsonify({"message": "Success"}), 200

@admin_bp.route('/student/action/<int:student_id>', methods=['POST'])
def student_action(student_id):
    data = request.get_json()
    action = data.get('action') # 'blacklist' or 'activate'
    student = Student.query.get_or_404(student_id)
    user = User.query.get(student.user_id)
    
    if action == 'blacklist':
        user.active = False
    elif action == 'activate':
        user.active = True
        
    db.session.commit()
    return jsonify({"message": "Success"}), 200




