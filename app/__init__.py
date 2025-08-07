from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate  # ✅ New import

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()  # ✅ New object

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lekhapath.db'
    app.config['UPLOAD_FOLDER'] = 'app/uploads'

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)  # ✅ Initialize Flask-Migrate
    login_manager.login_view = 'auth.login'

    # ✅ Fix: Add user_loader
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.upload import upload_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.feedback import feedback_bp  # ✅ Added

    app.register_blueprint(auth_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(feedback_bp)  # ✅ Registered

    # ✅ This handles root route
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    return app
