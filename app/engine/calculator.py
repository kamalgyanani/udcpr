from app.models import Rule_FSI, Rule_Factors

class ProjectCalculator:
    def __init__(self, project_data):
        """
        project_data: Dictionary or Project object containing:
            - plot_area_m2
            - area_road_widening
            - area_reservation
            - road_width
            - authority_type
            - zone_type
            - is_redevelopment
            - green_building_grade
            - asr_rate
            - construction_cost_sqft
        """
        self.data = project_data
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

        # Find applicable rule
        # road_width must be > min and <= max, or similar logic.
        # Typically FSI rules are "up to X width" or "between X and Y".
        # We'll assume the rules cover ranges.
        rule = Rule_FSI.query.filter(
            Rule_FSI.authority_type == authority,
            Rule_FSI.zone_type == zone,
            Rule_FSI.min_road_width < road_width,
            Rule_FSI.max_road_width >= road_width
        ).first()

        # Fallback if no exact rule found (e.g. if road width is huge, take the max one)
        if not rule:
             rule = Rule_FSI.query.filter(
                Rule_FSI.authority_type == authority,
                Rule_FSI.zone_type == zone
            ).order_by(Rule_FSI.max_road_width.desc()).first()

        if rule:
            basic_fsi = rule.basic_fsi
            premium_fsi = rule.premium_fsi
            tdr_loading = rule.tdr_loading
            max_fsi_cap = rule.max_fsi_cap
        else:
            # Default fallback if database empty or no match
            basic_fsi = 1.1
            premium_fsi = 0.5
            tdr_loading = 0.4
            max_fsi_cap = None

        # 3. Incentive Calculation
        incentive_factor = 1.0
        if self.data.get('is_redevelopment'):
            incentive_factor += 0.30 # 30% Bonus

        green_grade = self.data.get('green_building_grade', 'None')
        if green_grade == 'Gold':
            incentive_factor += 0.05
        elif green_grade == 'Silver':
             incentive_factor += 0.03 # Assuming silver has some benefit too, or 0 if strictly Gold

        # Apply incentives to Basic FSI (Usually incentives apply to base potential)
        # Note: PRD says "Add 30% to Base FSI".
        # Interpretation: adjusted_basic_fsi = basic_fsi * 1.30 or basic_fsi + 0.30?
        # Usually in UDCPR it's percentage of Basic FSI. Let's assume multiplicative for bonus.
        # However, "Add 30% to Base FSI" could mean Basic FSI becomes 1.1 + 0.3 = 1.4.
        # Let's stick to simple addition if it's "Add", but usually it's a multiplier.
        # Given "Bonus", I will treat it as a multiplier on the Basic component or just an additional FSI value.
        # Let's assume it scales the Total Permissible FSI or just Basic.
        # PRD: "Add 30% to Base FSI (Regulation 6.14)".
        # Implementation: We will increase the Basic FSI value by 30%.

        adjusted_basic_fsi = basic_fsi * incentive_factor # Scaling basic FSI

        # Total FSI Components
        # In-Situ FSI: "Add credit for area_road_widening back to the total potential"
        # This usually means you get FSI on the Gross area, or you get specific credit.
        # PRD says: "Add credit for area_road_widening back to the total potential."
        # Often this means the area lost to road widening is added back as BUA.
        # BUA from Road Widening = area_road_widening * 1 (or specific factor).
        # Let's assume factor 1 for simplicity (FSI 1.0 on surrendered land).

        # Total Permissible FSI (Ratio)
        total_fsi_ratio = adjusted_basic_fsi + premium_fsi + tdr_loading

        if max_fsi_cap and total_fsi_ratio > max_fsi_cap:
            total_fsi_ratio = max_fsi_cap

        self.results['basic_fsi'] = basic_fsi
        self.results['premium_fsi'] = premium_fsi
        self.results['tdr_loading'] = tdr_loading
        self.results['total_fsi_ratio'] = total_fsi_ratio

        # 4. Area Totals
        # Permissible BUA = (Net Area * Total FSI) + Ancillary Area (60% for Residential).
        # Note: In-Situ FSI usually adds BUA directly.

        base_potential_bua = net_plot_area * total_fsi_ratio

        # Add Road Widening Credit (In-Situ)
        road_widening_bua = road_widening * 1.0 # Assuming 1.0 FSI for handed over land

        total_bua_potential = base_potential_bua + road_widening_bua

        # Ancillary Area
        ancillary_area = total_bua_potential * 0.60

        total_construction_area = total_bua_potential + ancillary_area

        self.results['base_potential_bua'] = base_potential_bua
        self.results['road_widening_bua'] = road_widening_bua
        self.results['ancillary_area'] = ancillary_area
        self.results['total_bua_m2'] = total_construction_area
        self.results['total_fsi_consumed'] = total_fsi_ratio # Display purposes

        # 5. Cost Estimation
        asr_rate = float(self.data.get('asr_rate', 0))
        const_cost_rate = float(self.data.get('construction_cost_sqft', 0))
        # Convert sqft rate to sqm
        const_cost_sqm = const_cost_rate * 10.764

        # Premium Cost = Premium FSI Area * ASR Rate * 0.35
        # Premium FSI Area is the portion of BUA coming from Premium FSI.
        # Premium BUA = Net Area * Premium FSI
        premium_bua = net_plot_area * premium_fsi
        premium_cost = premium_bua * asr_rate * 0.35

        # Ancillary Cost = Ancillary Area * ASR Rate * 0.10
        ancillary_cost = ancillary_area * asr_rate * 0.10

        # Construction Cost
        construction_cost = total_construction_area * const_cost_sqm

        total_project_cost = premium_cost + ancillary_cost + construction_cost

        self.results['premium_cost'] = premium_cost
        self.results['ancillary_cost'] = ancillary_cost
        self.results['construction_cost'] = construction_cost
        self.results['total_project_cost'] = total_project_cost

        return self.results
