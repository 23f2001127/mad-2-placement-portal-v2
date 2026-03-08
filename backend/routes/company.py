from flask import Blueprint, jsonify, request
from models import db
from models.company import Company
from models.drive import Drive
from datetime import datetime

company_bp = Blueprint('company', __name__)

@company_bp.route('/dashboard-data/<int:user_id>', methods=['GET'])
def get_dashboard_data(user_id):
    company = Company.query.filter_by(user_id=user_id).first_or_404()
    drives = Drive.query.filter_by(company_id=company.id).all()
    
    # Statistics Calculation
    stats = {
        "job_postings": len(drives),
        "applications": 0, # Placeholder for Milestone 5
        "shortlisted": 0,  # Placeholder for Milestone 5
        "placed": 0        # Placeholder for Milestone 5
    }
    
    return jsonify({
        "company_id": company.id,
        "name": company.name,
        "status": company.status,
        "stats": stats
    }), 200

@company_bp.route('/create-drive', methods=['POST'])
def create_drive():
    data = request.get_json()
    deadline_date = datetime.strptime(data['deadline'], '%Y-%m-%d').date()

    new_drive = Drive(
        company_id=data['company_id'],
        title=data['title'],
        salary=data['salary'],
        cgpa_requirement=data['cgpa_requirement'],
        experience_required=data.get('experience', 0),
        skills_required=data['skills'],
        deadline=deadline_date,
        description=data.get('description', ''),
        status='pending' # Gatekeeping for Admin review
    )
    
    db.session.add(new_drive)
    db.session.commit()
    return jsonify({"message": "Drive posted successfully!"}), 201

@company_bp.route('/my-drives/<int:company_id>', methods=['GET'])
def get_my_drives(company_id):
    # Fetch all drives belonging to this company
    drives = Drive.query.filter_by(company_id=company_id).all()
    drive_list = []
    
    for d in drives:
        drive_list.append({
            "id": d.id,
            "title": d.title,
            "status": d.status,
            "deadline": str(d.deadline),
            "applicants": 0  # Placeholder for Milestone 5
        })
    
    return jsonify(drive_list), 200