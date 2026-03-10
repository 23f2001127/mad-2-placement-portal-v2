#Importing SQLAlchemy for database management
from flask_sqlalchemy import SQLAlchemy

#Initialising SQLAlchemy to be used across the application
db = SQLAlchemy()

# Importing all models to register with SQLAlchemy
from .user import User
from .student import Student
from .company import Company
from .drive import Drive
from .application import Application
from .placement import Placement




