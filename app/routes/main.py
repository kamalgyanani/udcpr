from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Project, Rule_FSI, Rule_Factors
from app.engine.calculator import Calculator
from datetime import datetime

bp = Blueprint('main', __name__)

@bp.route('/')
@login_required
def dashboard():
    projects = Project.query.filter_by(user_id=current_user.id).order_by(Project.created_at.desc()).all()

    total_projects = len(projects)
    pending_projects = len([p for p in projects if not p.is_final_version])
    completed_projects = total_projects - pending_projects

    return render_template('dashboard.html',
                           projects=projects,
                           total=total_projects,
                           pending=pending_projects,
                           completed=completed_projects)

@bp.route('/calculator/new')
@login_required
def new_project():
    project = Project(user_id=current_user.id, client_name="New Project")
    db.session.add(project)
    db.session.commit()
    return redirect(url_for('main.calculator', project_id=project.id))

@bp.route('/calculator/<int:project_id>', methods=['GET', 'POST'])
@login_required
def calculator(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403

    if request.method == 'POST':
        # AJAX Save / Calculate
        data = request.json

        # Update Project
        project.client_name = data.get('client_name')
        project.location = data.get('location')
        project.plot_area_m2 = float(data.get('plot_area_m2', 0))
        project.plot_length = float(data.get('plot_length', 0))
        project.plot_width = float(data.get('plot_width', 0))
        project.area_road_widening = float(data.get('area_road_widening', 0))
        project.area_amenity_space = float(data.get('area_amenity_space', 0))
        project.area_reservation = float(data.get('area_reservation', 0))
        project.road_width = float(data.get('road_width', 0))
        project.jurisdiction = data.get('jurisdiction')
        project.building_use = data.get('building_use')
        project.is_redevelopment = bool(data.get('is_redevelopment'))
        project.green_building_grade = data.get('green_building_grade')
        project.asr_rate = float(data.get('asr_rate', 0))
        project.land_cost_sqft = float(data.get('land_cost_sqft', 0))
        project.const_cost_sqft = float(data.get('const_cost_sqft', 0))

        # Run Calculation
        rules_fsi = Rule_FSI.query.all()
        rules_factors = Rule_Factors.query.all()
        calc = Calculator(project, rules_fsi, rules_factors)
        results = calc.calculate()

        # Update Results in DB
        project.net_plot_area_m2 = results['net_plot_area_m2']
        project.total_fsi_used = results['total_fsi_used']
        project.total_bua_m2 = results['total_bua_m2']
        project.estimated_profit = results['estimated_profit']

        db.session.commit()

        return jsonify(results)

    # Initial Render
    return render_template('calculator.html', project=project)
