from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Project, Rule_FSI
from app.extensions import db
from app.engine.calculator import ProjectCalculator

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    projects = Project.query.filter_by(user_id=current_user.id).order_by(Project.created_at.desc()).all()
    return render_template('main/dashboard.html', projects=projects)

@bp.route('/calculator', methods=['GET', 'POST'])
@login_required
def calculator():
    if request.method == 'POST':
        # Handle logic here or in a separate save route.
        # For now, let's assume the frontend sends AJAX to /save_project,
        # or a standard form post.
        # Based on PRD "Save Project" button, it might be AJAX.
        # But if standard form:
        pass

    # Pre-fetch some data for dropdowns if needed, or template can handle it
    return render_template('main/calculator.html')

@bp.route('/save_project', methods=['POST'])
@login_required
def save_project():
    data = request.form.to_dict()

    # Check if updating or creating
    project_id = data.get('project_id')

    # Normalize booleans
    is_redev = 'is_redevelopment' in data

    # Create dictionary for calculator
    calc_input = {
        'plot_area_m2': float(data.get('plot_area_m2', 0)),
        'area_road_widening': float(data.get('area_road_widening', 0)),
        'area_reservation': float(data.get('area_reservation', 0)),
        'road_width': float(data.get('road_width', 0)),
        'authority_type': data.get('authority_type'),
        'zone_type': data.get('zone_type'),
        'is_redevelopment': is_redev,
        'green_building_grade': data.get('green_building_grade'),
        'asr_rate': float(data.get('asr_rate', 0)),
        'construction_cost_sqft': float(data.get('construction_cost_sqft', 0)),
    }

    engine = ProjectCalculator(calc_input)
    results = engine.calculate()

    if project_id:
        project = Project.query.get_or_404(project_id)
        if project.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
    else:
        project = Project(user_id=current_user.id)

    # Populate Project object
    project.client_name = data.get('client_name')
    project.location = data.get('location')
    project.plot_area_m2 = calc_input['plot_area_m2']
    project.area_road_widening = calc_input['area_road_widening']
    project.area_reservation = calc_input['area_reservation']
    project.net_plot_area_m2 = results['net_plot_area_m2']
    project.road_width = calc_input['road_width']
    project.authority_type = calc_input['authority_type']
    project.zone_type = calc_input['zone_type']
    project.is_redevelopment = calc_input['is_redevelopment']
    project.green_building_grade = calc_input['green_building_grade']
    project.asr_rate = calc_input['asr_rate']
    project.construction_cost_sqft = calc_input['construction_cost_sqft']

    project.total_fsi_consumed = results['total_fsi_consumed']
    project.total_bua_m2 = results['total_bua_m2']
    project.total_project_cost = results['total_project_cost']

    db.session.add(project)
    db.session.commit()

    flash('Project saved successfully!')
    return redirect(url_for('main.dashboard'))

@bp.route('/calculate_api', methods=['POST'])
@login_required
def calculate_api():
    """API for real-time calculation updates if needed"""
    data = request.json
    engine = ProjectCalculator(data)
    results = engine.calculate()
    return jsonify(results)

@bp.route('/project/<int:id>/report')
@login_required
def report(id):
    project = Project.query.get_or_404(id)
    if project.user_id != current_user.id:
        flash('Unauthorized access')
        return redirect(url_for('main.dashboard'))

    # Re-calculate to get detailed breakdown components not stored in DB
    # Or rely on stored totals. The Calculator engine returns detailed breakdown.
    # We should re-run calculation to pass details to the report.
    calc_input = {
        'plot_area_m2': project.plot_area_m2,
        'area_road_widening': project.area_road_widening,
        'area_reservation': project.area_reservation,
        'road_width': project.road_width,
        'authority_type': project.authority_type,
        'zone_type': project.zone_type,
        'is_redevelopment': project.is_redevelopment,
        'green_building_grade': project.green_building_grade,
        'asr_rate': project.asr_rate,
        'construction_cost_sqft': project.construction_cost_sqft,
    }
    engine = ProjectCalculator(calc_input)
    results = engine.calculate()

    return render_template('main/report_pdf.html', project=project, results=results)

@bp.route('/project/<int:id>/delete')
@login_required
def delete_project(id):
    project = Project.query.get_or_404(id)
    if project.user_id != current_user.id:
        flash('Unauthorized access')
        return redirect(url_for('main.dashboard'))

    db.session.delete(project)
    db.session.commit()
    flash('Project deleted.')
    return redirect(url_for('main.dashboard'))
