from fastapi import APIRouter, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional

from app.database import SessionLocal
from app.models import User, Project
from app.dependencies import get_db
from app.security import get_current_user, get_current_active_user
from app.engine.calculator import ProjectCalculator

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def index(request: Request, user: Optional[User] = Depends(get_current_user)):
    if user:
        return RedirectResponse(url="/dashboard")
    return RedirectResponse(url="/login")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    projects = db.query(Project).filter(Project.user_id == user.id).order_by(Project.created_at.desc()).all()
    return templates.TemplateResponse("main/dashboard.html", {
        "request": request,
        "projects": projects,
        "current_user": user
    })

@router.get("/calculator", response_class=HTMLResponse)
async def calculator_page(
    request: Request,
    user: User = Depends(get_current_active_user)
):
    return templates.TemplateResponse("main/calculator.html", {
        "request": request,
        "current_user": user
    })

@router.post("/calculate_api")
async def calculate_api(
    request: Request,
    data: dict,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Data comes as JSON
    engine = ProjectCalculator(data, db)
    results = engine.calculate()
    return results

@router.post("/save_project")
async def save_project(
    request: Request,
    client_name: str = Form(...),
    location: str = Form(None),
    plot_area_m2: float = Form(...),
    area_road_widening: float = Form(0.0),
    area_reservation: float = Form(0.0),
    road_width: float = Form(...),
    authority_type: str = Form(...),
    zone_type: str = Form(...),
    is_redevelopment: bool = Form(False),
    green_building_grade: str = Form("None"),
    asr_rate: float = Form(0.0),
    construction_cost_sqft: float = Form(0.0),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Create input dict for calculator
    calc_input = {
        'plot_area_m2': plot_area_m2,
        'area_road_widening': area_road_widening,
        'area_reservation': area_reservation,
        'road_width': road_width,
        'authority_type': authority_type,
        'zone_type': zone_type,
        'is_redevelopment': is_redevelopment,
        'green_building_grade': green_building_grade,
        'asr_rate': asr_rate,
        'construction_cost_sqft': construction_cost_sqft
    }

    engine = ProjectCalculator(calc_input, db)
    results = engine.calculate()

    project = Project(
        user_id=user.id,
        client_name=client_name,
        location=location,
        plot_area_m2=plot_area_m2,
        area_road_widening=area_road_widening,
        area_reservation=area_reservation,
        net_plot_area_m2=results['net_plot_area_m2'],
        road_width=road_width,
        authority_type=authority_type,
        zone_type=zone_type,
        is_redevelopment=is_redevelopment,
        green_building_grade=green_building_grade,
        asr_rate=asr_rate,
        construction_cost_sqft=construction_cost_sqft,
        total_fsi_consumed=results['total_fsi_consumed'],
        total_bua_m2=results['total_bua_m2'],
        total_project_cost=results['total_project_cost']
    )

    db.add(project)
    db.commit()

    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/project/{id}/report", response_class=HTMLResponse)
async def report(
    id: int,
    request: Request,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == id).first()
    if not project or project.user_id != user.id:
        return RedirectResponse(url="/dashboard")

    # Re-calculate for details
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
    engine = ProjectCalculator(calc_input, db)
    results = engine.calculate()

    return templates.TemplateResponse("main/report_pdf.html", {
        "request": request,
        "project": project,
        "results": results,
        "current_user": user
    })

@router.get("/project/{id}/delete")
async def delete_project(
    id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == id).first()
    if project and project.user_id == user.id:
        db.delete(project)
        db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
