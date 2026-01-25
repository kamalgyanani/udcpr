from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = 'user'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(128))

    projects = relationship('Project', back_populates='owner')

class Project(Base):
    __tablename__ = 'project'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    client_name = Column(String(100), nullable=False)
    location = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Plot Inputs
    plot_area_m2 = Column(Float, nullable=False)
    area_road_widening = Column(Float, default=0.0)
    area_reservation = Column(Float, default=0.0)
    net_plot_area_m2 = Column(Float) # Calculated

    # Regulatory Inputs
    road_width = Column(Float, nullable=False)
    authority_type = Column(String(50), nullable=False)
    zone_type = Column(String(50), nullable=False)

    # Incentives
    is_redevelopment = Column(Boolean, default=False)
    green_building_grade = Column(String(20), default='None')

    # Financials
    asr_rate = Column(Float, default=0.0)
    construction_cost_sqft = Column(Float, default=0.0)

    # Saved Results
    total_fsi_consumed = Column(Float)
    total_bua_m2 = Column(Float)
    total_project_cost = Column(Float)

    owner = relationship('User', back_populates='projects')

class Rule_FSI(Base):
    __tablename__ = 'rule_fsi'

    id = Column(Integer, primary_key=True, index=True)
    authority_type = Column(String(50), nullable=False)
    zone_type = Column(String(50), nullable=False)
    min_road_width = Column(Float, nullable=False)
    max_road_width = Column(Float, nullable=False)
    basic_fsi = Column(Float, default=0.0)
    premium_fsi = Column(Float, default=0.0)
    tdr_loading = Column(Float, default=0.0)
    max_fsi_cap = Column(Float, nullable=True)

class Rule_Factors(Base):
    __tablename__ = 'rule_factors'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    value = Column(Float, nullable=False)
    description = Column(String(200))
