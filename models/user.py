#Importing libraries and modules
from . import db

#Database schema for Users details
class User(db.Model):
    __tablename__='user'
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(50),unique=True,nullable=False)
    username=db.Column(db.String(50),unique=True,nullable=False)
    password=db.Column(db.String(100),nullable=False)
    role=db.Column(db.String(7),nullable=False) 
    active=db.Column(db.Boolean,default=True)
    student=db.relationship('Student',backref='user',uselist=False)
    company=db.relationship('Company',backref='user',uselist=False)

