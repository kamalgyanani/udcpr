from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    projects = db.relationship('Project', backref='owner', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Plot Inputs
    plot_area_m2 = db.Column(db.Float, nullable=False)
    area_road_widening = db.Column(db.Float, default=0.0)
    area_reservation = db.Column(db.Float, default=0.0)
    net_plot_area_m2 = db.Column(db.Float) # Calculated

    # Regulatory Inputs
    road_width = db.Column(db.Float, nullable=False)
    authority_type = db.Column(db.String(50), nullable=False) # Corporation, Council
    zone_type = db.Column(db.String(50), nullable=False) # Non-Congested, Congested, TOD

    # Incentives
    is_redevelopment = db.Column(db.Boolean, default=False)
    green_building_grade = db.Column(db.String(20), default='None') # None, Silver, Gold

    # Financials
    asr_rate = db.Column(db.Float, default=0.0)
    construction_cost_sqft = db.Column(db.Float, default=0.0)

    # Saved Results
    total_fsi_consumed = db.Column(db.Float)
    total_bua_m2 = db.Column(db.Float)
    total_project_cost = db.Column(db.Float)

    # Store detailed breakdown as JSON if needed later, but simple columns for now

class Rule_FSI(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    authority_type = db.Column(db.String(50), nullable=False)
    zone_type = db.Column(db.String(50), nullable=False)
    min_road_width = db.Column(db.Float, nullable=False)
    max_road_width = db.Column(db.Float, nullable=False)
    basic_fsi = db.Column(db.Float, default=0.0)
    premium_fsi = db.Column(db.Float, default=0.0)
    tdr_loading = db.Column(db.Float, default=0.0)
    max_fsi_cap = db.Column(db.Float, nullable=True) # Hard limit if any

class Rule_Factors(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
