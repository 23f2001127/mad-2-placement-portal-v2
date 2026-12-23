#Importing Libraries and Modules
import os
from flask import Flask,render_template,send_from_directory,jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from celery import Celery
from celery.schedules import crontab
from flask_mail import Mail
from extensions import cache,mail
from models import db
from models.user import User

#Initializing Flask Application
app=Flask(__name__,static_folder='static',template_folder='templates')
CORS(app)

# Initializing the cache with the app
cache_config={
    "DEBUG": True,
    "CACHE_TYPE": "RedisCache",
    "CACHE_REDIS_URL": "redis://localhost:6379/0",
    "CACHE_DEFAULT_TIMEOUT": 300 
}
cache.init_app(app, config=cache_config)

#Configuration for uploads and downloads
UPLOAD_FOLDER=os.path.join(app.root_path,'uploads/resumes')
os.makedirs(UPLOAD_FOLDER,exist_ok=True)
app.config['UPLOAD_FOLDER']=UPLOAD_FOLDER
CSV_FOLDER=os.path.join(app.root_path,'static/downloads')
os.makedirs(CSV_FOLDER,exist_ok=True)
app.config['CSV_FOLDER']=CSV_FOLDER

#Configuring the database
BASE_DIR=os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///'+os.path.join(BASE_DIR,'instance','placement_portal.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
app.config["SECRET_KEY"]="placementportal_secret_key"

#Configuring SMTP for emailing
app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT']=587
app.config['MAIL_USE_TLS']=True
app.config['MAIL_USERNAME']=os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD']=os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER']=os.environ.get('MAIL_USERNAME')
mail.init_app(app)

#Configuring Redis
app.config['broker_url']='redis://localhost:6379/0'
app.config['result_backend']='redis://localhost:6379/0'
app.config['timezone']='Asia/Kolkata' 
db.init_app(app)

#Configuring Celery
def make_celery(app):
    celery=Celery(app.import_name, broker=app.config['broker_url'])
    celery.conf.update(app.config)
    celery.conf.beat_schedule={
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
    celery.Task=ContextTask
    celery.set_default()
    return celery
celery=make_celery(app)

#Importing routes and tasks after initializing the app and celery to avoid circular imports
import tasks 
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.company import company_bp
from routes.student import student_bp

#Route for home page
@app.route('/')
def index():
    return render_template('index.html')

#Route for serving uploaded files
@app.route('/uploads/resumes/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

#Route for serving downloadable CSV files
@app.route('/downloads/<filename>')
def download_csv(filename):
    return send_from_directory(app.config['CSV_FOLDER'], filename, as_attachment=True)

#Registering Blueprints for authorisation, admin, company and student dashboards
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')
app.register_blueprint(student_bp, url_prefix='/student')

#Test route to trigger background tasks for reminders and reports
@app.route('/test-scheduled-jobs')
def test_jobs():
    tasks.send_daily_reminders.delay()
    tasks.send_monthly_report.delay()
    return jsonify({"message": "Background reminder and report tasks triggered successfully!"})

#Initializing the database with predefined admin
with app.app_context():
    db.create_all() 
    if not User.query.filter_by(username="admin").first():
        hashed_pw = generate_password_hash("admin123")
        db.session.add(User(name="Admin", email="admin@placement.com", username="admin", password=hashed_pw, role="admin"))
        db.session.commit()
        print("Default admin added.")

#Running the Flask application on debug mode
if __name__=="__main__":
    app.run(host='0.0.0.0',port=5000,debug=True)

