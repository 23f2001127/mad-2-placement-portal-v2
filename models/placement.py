#Importing libraries and modules
from . import db

#Database schema for Placement details
class Placement(db.Model):
    __tablename__='placement'
    id=db.Column(db.Integer,primary_key=True)
    student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
    company_id=db.Column(db.Integer,db.ForeignKey('company.id'),nullable=False)
    position=db.Column(db.String(100),nullable=False)
    salary=db.Column(db.Integer,nullable=False)
    joining_date=db.Column(db.Date,nullable=False)

