from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    projects = db.relationship('Project', backref='author', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # Metadata
    client_name = db.Column(db.String(128))
    location = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_final_version = db.Column(db.Boolean, default=False)

    # Geometry Inputs
    plot_area_m2 = db.Column(db.Float, default=0.0)
    plot_length = db.Column(db.Float, default=0.0)
    plot_width = db.Column(db.Float, default=0.0)

    # Deductions
    area_road_widening = db.Column(db.Float, default=0.0)
    area_amenity_space = db.Column(db.Float, default=0.0)
    area_reservation = db.Column(db.Float, default=0.0)

    # Calculated Field (Stored for convenience, or calculated on fly)
    net_plot_area_m2 = db.Column(db.Float, default=0.0)

    # Regulatory Inputs
    road_width = db.Column(db.Float, default=0.0)
    jurisdiction = db.Column(db.String(64)) # Congested, Non-Congested, TOD
    building_use = db.Column(db.String(64)) # Resi, Comm

    # Incentives
    is_redevelopment = db.Column(db.Boolean, default=False)
    green_building_grade = db.Column(db.String(64)) # None, Silver, Gold

    # Financial Inputs
    asr_rate = db.Column(db.Float, default=0.0)
    land_cost_sqft = db.Column(db.Float, default=0.0)
    const_cost_sqft = db.Column(db.Float, default=0.0)

    # Results Snapshot
    total_fsi_used = db.Column(db.Float, default=0.0)
    total_bua_m2 = db.Column(db.Float, default=0.0)
    estimated_profit = db.Column(db.Float, default=0.0)

class Rule_FSI(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    min_road = db.Column(db.Float, nullable=False)
    max_road = db.Column(db.Float, nullable=False)
    jurisdiction = db.Column(db.String(64), nullable=False) # To distinguish rules
    basic_fsi = db.Column(db.Float, default=0.0)
    premium_fsi = db.Column(db.Float, default=0.0)
    tdr_loading = db.Column(db.Float, default=0.0)
    max_cap = db.Column(db.Float, default=0.0)

class Rule_Factors(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(256))
