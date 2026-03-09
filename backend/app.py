import os
from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from models import db

from models.user import User
from models.student import Student
from models.company import Company
from models.drive import Drive
from models.application import Application 
from models.placement import Placement

from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.company import company_bp
from routes.student import student_bp

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Requirement 11: Setup for Resume PDF Uploads
UPLOAD_FOLDER = os.path.join(app.root_path, 'uploads/resumes')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')
app.register_blueprint(student_bp, url_prefix='/student')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SECRET_KEY"] = "placementportal_secret_key"

db.init_app(app)

@app.route('/')
def index():
    return render_template('index.html')

# Requirement 11: Route to serve uploaded resumes to companies
@app.route('/uploads/resumes/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

with app.app_context():
    db.create_all() 
    
    if not User.query.filter_by(username="admin").first():
        hashed_pw = generate_password_hash("admin123")
        db.session.add(User(
            name="Admin",
            email="admin@placement.com",
            username="admin",
            password=hashed_pw,
            role="admin"
        ))
        db.session.commit()
        print("Default admin added.")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)