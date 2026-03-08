# --- application.py ---
from . import db
from datetime import datetime

class Application(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    # Correctly references the 'drives' table
    job_id = db.Column(db.Integer, db.ForeignKey('drives.id'), nullable=False)
    date_applied = db.Column(db.Date, default=datetime.utcnow, nullable=False)
    
    status = db.Column(db.String(30), default="applied")
    feedback = db.Column(db.Text, nullable=True)
    interview_schedule = db.Column(db.String(200), nullable=True)
    offer_letter_path = db.Column(db.String(255), nullable=True)

    # These two lines create the bidirectional mapping for everyone
    student = db.relationship('Student', backref='my_applications')
    drive = db.relationship('Drive', backref='all_applications')