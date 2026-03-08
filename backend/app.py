# Placement Portal App

# Importing Libraries
from flask import Flask, render_template
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from models import db
from models.user import User
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.company import company_bp

# Initialising Flask Application
# We specify static and template folders to match your new structure
app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app) # Enable Cross-Origin Resource Sharing

# Registering Blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')

# Configuring database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SECRET_KEY"] = "placementportal_secret_key"

# Initialising database with app
db.init_app(app)

# Route to serve the Vue.js Single Page Application [cite: 16, 17]
@app.route('/')
def index():
    return render_template('index.html')

# Creating database schemas and default Admin
with app.app_context():
    db.create_all() # Tables are created programmatically [cite: 25, 26]
    if not User.query.filter_by(username="admin").first():
        hashed_pw = generate_password_hash("admin123")
        default_admin = User(
            name="Admin",
            email="admin@placement.com",
            username="admin",
            password=hashed_pw,
            role="admin" # Admin is the pre-existing superuser [cite: 31, 33]
        )
        db.session.add(default_admin)
        db.session.commit()
        print("Default admin added.")

# Running Flask app on debug mode and port 5000
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)




