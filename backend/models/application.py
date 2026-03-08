# Database for Application details
from . import db
class Application(db.Model):
    __tablename__='applications'
    id=db.Column(db.Integer,primary_key=True)
    student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
    job_id=db.Column(db.Integer,db.ForeignKey('drives.id'),nullable=False)
    date_applied=db.Column(db.Date,nullable=False)
    status=db.Column(db.String(20),default="applied")




