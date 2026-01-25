from sqlalchemy.orm import Session
from app.models import Rule_FSI, Rule_Factors

class ProjectCalculator:
    def __init__(self, project_data, db: Session):
        """
        project_data: Dictionary containing project inputs
        db: SQLAlchemy Session
        """
        self.data = project_data
        self.db = db
        self.results = {}

    def calculate(self):
        # 1. Net Plot Calculation
        gross_area = float(self.data.get('plot_area_m2', 0))
        road_widening = float(self.data.get('area_road_widening', 0))
        reservation = float(self.data.get('area_reservation', 0))

        net_plot_area = gross_area - road_widening - reservation
        self.results['net_plot_area_m2'] = net_plot_area

        # 2. Base FSI Lookup
        road_width = float(self.data.get('road_width', 0))
        authority = self.data.get('authority_type')
        zone = self.data.get('zone_type')

        rule = self.db.query(Rule_FSI).filter(
            Rule_FSI.authority_type == authority,
            Rule_FSI.zone_type == zone,
            Rule_FSI.min_road_width < road_width,
            Rule_FSI.max_road_width >= road_width
        ).first()

        # Fallback
        if not rule:
             rule = self.db.query(Rule_FSI).filter(
                Rule_FSI.authority_type == authority,
                Rule_FSI.zone_type == zone
            ).order_by(Rule_FSI.max_road_width.desc()).first()

        if rule:
            basic_fsi = rule.basic_fsi
            premium_fsi = rule.premium_fsi
            tdr_loading = rule.tdr_loading
            max_fsi_cap = rule.max_fsi_cap
        else:
            basic_fsi = 1.1
            premium_fsi = 0.5
            tdr_loading = 0.4
            max_fsi_cap = None

        # 3. Incentive Calculation
        incentive_factor = 1.0
        if self.data.get('is_redevelopment'):
            incentive_factor += 0.30

        green_grade = self.data.get('green_building_grade', 'None')
        if green_grade == 'Gold':
            incentive_factor += 0.05
        elif green_grade == 'Silver':
             incentive_factor += 0.03

        adjusted_basic_fsi = basic_fsi * incentive_factor

        # Total FSI Components
        total_fsi_ratio = adjusted_basic_fsi + premium_fsi + tdr_loading

        if max_fsi_cap and total_fsi_ratio > max_fsi_cap:
            total_fsi_ratio = max_fsi_cap

        self.results['basic_fsi'] = basic_fsi
        self.results['premium_fsi'] = premium_fsi
        self.results['tdr_loading'] = tdr_loading
        self.results['total_fsi_ratio'] = total_fsi_ratio

        # 4. Area Totals
        base_potential_bua = net_plot_area * total_fsi_ratio

        road_widening_bua = road_widening * 1.0

        total_bua_potential = base_potential_bua + road_widening_bua

        ancillary_area = total_bua_potential * 0.60

        total_construction_area = total_bua_potential + ancillary_area

        self.results['base_potential_bua'] = base_potential_bua
        self.results['road_widening_bua'] = road_widening_bua
        self.results['ancillary_area'] = ancillary_area
        self.results['total_bua_m2'] = total_construction_area
        self.results['total_fsi_consumed'] = total_fsi_ratio

        # 5. Cost Estimation
        asr_rate = float(self.data.get('asr_rate', 0))
        const_cost_rate = float(self.data.get('construction_cost_sqft', 0))
        const_cost_sqm = const_cost_rate * 10.764

        premium_bua = net_plot_area * premium_fsi
        premium_cost = premium_bua * asr_rate * 0.35

        ancillary_cost = ancillary_area * asr_rate * 0.10

        construction_cost = total_construction_area * const_cost_sqm

        total_project_cost = premium_cost + ancillary_cost + construction_cost

        self.results['premium_cost'] = premium_cost
        self.results['ancillary_cost'] = ancillary_cost
        self.results['construction_cost'] = construction_cost
        self.results['total_project_cost'] = total_project_cost

        return self.results
