# Database for Student details
from . import db
class Student(db.Model):
    __tablename__='student'
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    course=db.Column(db.String(100),nullable=False)
    department=db.Column(db.String(100),nullable=False)
    graduation_year=db.Column(db.Integer,nullable=False)
    cgpa=db.Column(db.Float,nullable=False)
    skills=db.Column(db.String(200),nullable=False)
    experience=db.Column(db.Integer,nullable=True)
    resume=db.Column(db.String(200),nullable=True)
    status=db.Column(db.String(20),default="active")
    applications=db.relationship('Application',backref='student',lazy=True)




