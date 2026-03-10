# --- drive.py ---
from . import db

class Drive(db.Model):
    __tablename__='drives'
    id=db.Column(db.Integer,primary_key=True)
    company_id=db.Column(db.Integer,db.ForeignKey('company.id'),nullable=False)
    title=db.Column(db.String(100),nullable=False)
    salary=db.Column(db.Integer,nullable=False)
    cgpa_requirement=db.Column(db.Float,nullable=False)
    experience_required=db.Column(db.Integer,nullable=False)
    skills_required=db.Column(db.String(200),nullable=False)
    deadline=db.Column(db.Date,nullable=False)
    description=db.Column(db.Text,nullable=True)
    status=db.Column(db.String(20),default="pending")
    
    # REMOVED: applications relationship
    # You can still access applications via: drive_instance.all_applications