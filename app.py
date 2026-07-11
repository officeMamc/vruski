import os
from flask import Flask, redirect, url_for
from flask_login import current_user
from config import config
from extensions import db, login_manager
from models import User


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure instance folder exists
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.assessments import assessments_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(assessments_bp, url_prefix='/assessments')
    app.register_blueprint(reports_bp, url_prefix='/reports')

    # Root redirect
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.is_admin:
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('assessments.dashboard'))
        return redirect(url_for('auth.login'))

    # Create tables and seed admin on first run
    with app.app_context():
        db.create_all()
        _seed_admin()

    return app


def _seed_admin():
    """Create default admin account if none exists."""
    from models import User
    if not User.query.filter_by(role='admin').first():
        admin = User(
            username='admin',
            email='admin@mahaganapati.edu',
            full_name='Administrator',
            designation='System Administrator',
            role='admin',
        )
        admin.set_password('admin@123')
        db.session.add(admin)
        db.session.commit()
        print("[OK] Default admin created -- username: admin | password: admin@123")


if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5000)
