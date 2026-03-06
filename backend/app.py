from flask import Flask
import sqlalchemy
from application.models import User, Department, Doctor
from application.config import LocalDevelopmentConfig
from application.database import db
from application.security import jwt
from flask_cors import CORS
import os
from application.celery_init import celery_init_app
from celery.schedules import crontab
from application.caching import cache
from werkzeug.security import generate_password_hash
from application.routes.auth import bp_app as auth_bp
from application.routes.adminroutes import bp_app as admin_bp
from application.routes.doctorroutes import bp_app as doctor_bp
from application.routes.patientroutes import bp_app as patient_bp
app = None

def create_app():
    app = Flask(__name__)
    if os.getenv('ENV', "development") == "production":
        raise Exception("Currently no production config is setup")
    else:
        print("Starting Local Development")
        app.config.from_object(LocalDevelopmentConfig)
    
    # Create instance directory if it doesn't exist question asked in mad 1 viva 
    db_dir = app.config.get('SQLITE_DB_DIR')
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print(f"Created database directory: {db_dir}")
    
    db.init_app(app)
    jwt.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    cache.init_app(app)
    app.app_context().push()
    return app

app = create_app()
celery = celery_init_app(app)

with app.app_context():
    db.create_all()
    
    # Create default admin user
    admin = User.query.filter_by(email="admin@example.com").first()
    if not admin:
        admin = User(
            email="admin@example.com",
            password=generate_password_hash("admin123"),
            role='admin',
            full_name="System Administrator",
            phone="9999999999",
            address="Hospital Administration"
        )
        db.session.add(admin)
        try:
            db.session.commit()
            print("Default admin created: admin@example.com / admin123")
        except sqlalchemy.exc.IntegrityError as e:
            db.session.rollback()
            print("Admin user already exists")
    
    
from application.routes import *
from application.tasks import daily_reminder, monthly_report

@celery.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):
    # Should run daily at 8:00 AM
   
    sender.add_periodic_task(
        crontab(hour=8, minute=0),  # (minute='*/1') change for testing every 3 minutes
        daily_reminder.s(),
        name='daily-appointment-reminders'
    )

   
    
    sender.add_periodic_task(
        crontab(day_of_month=1, hour=9, minute=0),  # (minute='*/3') change for testing every 3 minutes
        monthly_report.s(),
        name='monthly-activity-report'
    )


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
