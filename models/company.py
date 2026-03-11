#Importing libraries and modules
from . import db

#Database schema for Company details
class Company(db.Model):
    __tablename__='company'
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    name=db.Column(db.String(100),nullable=False)
    industry=db.Column(db.String(100),nullable=False)
    location=db.Column(db.String(200),nullable=False)
    approved=db.Column(db.Boolean,default=False)
    drives=db.relationship('Drive',backref='company',lazy=True)
    status=db.Column(db.String(20),default="pending")

