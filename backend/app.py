import os
from flask import Flask, render_template, send_from_directory, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from celery import Celery
from celery.schedules import crontab
from flask_mail import Mail

from models import db
from models.user import User
from models.student import Student
from models.company import Company
from models.drive import Drive
from models.application import Application 
from models.placement import Placement

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

from flask_caching import Cache

# Configure Cache
cache_config = {
    "DEBUG": True,          # Keep this True for now to see cache logs
    "CACHE_TYPE": "RedisCache",
    "CACHE_REDIS_URL": "redis://localhost:6379/0",
    "CACHE_DEFAULT_TIMEOUT": 300 # 300 seconds = 5 minutes
}

cache = Cache(app, config=cache_config)

# --- FOLDER CONFIGURATION ---
UPLOAD_FOLDER = os.path.join(app.root_path, 'uploads/resumes')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

CSV_FOLDER = os.path.join(app.root_path, 'static/downloads')
os.makedirs(CSV_FOLDER, exist_ok=True)
app.config['CSV_FOLDER'] = CSV_FOLDER

# --- DATABASE CONFIGURATION ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Note: Ensure the 'instance' folder exists or use a direct path
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'placement_portal.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SECRET_KEY"] = "placementportal_secret_key"

# --- SMTP CONFIGURATION (GMAIL) ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'antareep576@gmail.com'
app.config['MAIL_PASSWORD'] = 'hasz ruxctvknodxr' 
app.config['MAIL_DEFAULT_SENDER'] = 'antareep576@gmail.com'

mail = Mail(app)

# --- CELERY & REDIS CONFIGURATION (MODERN FORMAT) ---
app.config['broker_url'] = 'redis://localhost:6379/0'
app.config['result_backend'] = 'redis://localhost:6379/0'
# Optional: also common to set timezone to avoid warnings
app.config['timezone'] = 'Asia/Kolkata' 

db.init_app(app)

def make_celery(app):
    # Use the lowercase 'broker_url' key here
    celery = Celery(app.import_name, broker=app.config['broker_url'])
    celery.conf.update(app.config)
    
    celery.conf.beat_schedule = {
        'daily-reminder-9am': {
            'task': 'tasks.send_daily_reminders',
            'schedule': crontab(hour=9, minute=0),
        },
        'monthly-admin-report': {
            'task': 'tasks.send_monthly_report',
            'schedule': crontab(day_of_month=1, hour=0, minute=0),
        },
    }

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
                
    celery.Task = ContextTask
    celery.set_default()
    return celery

celery = make_celery(app)

# --- ROUTES & BLUEPRINTS (MOVED TO BOTTOM TO PREVENT ASSERTION ERROR) ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/uploads/resumes/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/downloads/<filename>')
def download_csv(filename):
    return send_from_directory(app.config['CSV_FOLDER'], filename, as_attachment=True)

# Important: Import tasks and Blueprints here so they don't trigger double-registration
import tasks 
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.company import company_bp
from routes.student import student_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')
app.register_blueprint(student_bp, url_prefix='/student')

@app.route('/test-scheduled-jobs')
def test_jobs():
    tasks.send_daily_reminders.delay()
    tasks.send_monthly_report.delay()
    return jsonify({"message": "Background reminder and report tasks triggered successfully!"})

# --- DB INITIALIZATION ---
with app.app_context():
    db.create_all() 
    if not User.query.filter_by(username="admin").first():
        hashed_pw = generate_password_hash("admin123")
        db.session.add(User(name="Admin", email="admin@placement.com", username="admin", password=hashed_pw, role="admin"))
        db.session.commit()
        print("Default admin added.")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)