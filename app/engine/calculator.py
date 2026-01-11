from app.models import Rule_FSI, Rule_Factors

class Calculator:
    def __init__(self, project, rules_fsi, rules_factors):
        self.project = project
        self.rules_fsi = rules_fsi
        self.rules_factors = rules_factors

    def calculate(self):
        # 1. Net Plot Area
        deductions = (self.project.area_road_widening +
                      self.project.area_amenity_space +
                      self.project.area_reservation)
        net_plot_area = self.project.plot_area_m2 - deductions

        # 2. FSI Lookup
        # Find matching rule
        fsi_rule = None
        for rule in self.rules_fsi:
            if (rule.jurisdiction == self.project.jurisdiction and
                rule.min_road <= self.project.road_width < rule.max_road):
                fsi_rule = rule
                break

        if not fsi_rule:
            # Fallback or error logic
            basic_fsi = 1.1 # Default fallback
            premium_fsi = 0.5
            tdr = 0.4
        else:
            basic_fsi = fsi_rule.basic_fsi
            premium_fsi = fsi_rule.premium_fsi
            tdr = fsi_rule.tdr_loading

        # 3. Incentives
        incentive_fsi = 0.0
        if self.project.is_redevelopment:
            # Add 30% of Basic FSI (Assuming interpreted as such, or total base?)
            # PRD says "+30% FSI", usually implies 30% of base permissible or flat addition?
            # Assuming 30% of Basic for now as common practice, but PRD is "Add 30% Incentive FSI".
            # Let's treat it as a multiplier on Basic FSI.
            incentive_fsi = basic_fsi * 0.30

        # In-situ FSI from Road Widening
        # PRD: If road_widening_area > 0 -> Add area back as "In-situ FSI".
        # This adds to the BUA, not necessarily the FSI coefficient, but effectively it increases potential.
        # Let's calculate total permissible FSI Area first.

        # 4. Area Calculation
        # Total Permissible FSI Area = (Basic + Premium + TDR + Incentive) * Net Plot Area
        # NOTE: In-situ FSI is usually added ON TOP of this or part of it.
        # PRD says "Add area back as In-situ FSI". So we add the area directly.

        total_fsi_coeff = basic_fsi + premium_fsi + tdr
        # Incentive is FSI? Or Area? PRD: "+30% FSI". Let's assume coefficient.
        total_fsi_coeff += (0.30 if self.project.is_redevelopment else 0)

        permissible_fsi_area = total_fsi_coeff * net_plot_area

        if self.project.area_road_widening > 0:
            permissible_fsi_area += self.project.area_road_widening

        # Ancillary Area
        # 60% for Resi, 80% for Comm
        ancillary_factor = 0.80 if self.project.building_use == 'Comm' else 0.60
        ancillary_area = permissible_fsi_area * ancillary_factor

        total_bua = permissible_fsi_area + ancillary_area

        # 5. Cost Calculation
        # Premium Cost = Premium Area * ASR Rate * 0.35
        # Premium Area is (Premium FSI * Net Plot Area).
        # Does TDR cost money? Usually yes (buying TDR). PRD only mentions Premium Cost and Ancillary Cost logic.
        premium_rate_factor = self.get_factor('premium_rate', 0.35)
        premium_area = premium_fsi * net_plot_area
        premium_cost = premium_area * self.project.asr_rate * premium_rate_factor

        ancillary_cost_factor = self.get_factor('ancillary_cost_rate', 0.10) # Assuming 10% from PRD "ASR Rate * 0.10"
        ancillary_cost = ancillary_area * self.project.asr_rate * ancillary_cost_factor

        # Estimated Profit (Simple Calculation)
        # Revenue = Total BUA * Selling Price (Not in inputs? Using Land Cost + Const Cost vs ?)
        # PRD has `land_cost_sqft` and `const_cost_sqft`.
        # Profit = Revenue - Cost. But we don't have Revenue input (Sales Price).
        # Maybe "Estimated Profit" is just a placeholder or derived if we had sales price.
        # I'll sum up costs for now: Land Cost + Const Cost + Premium + Ancillary.
        # Land Cost = Plot Area * Land Cost SqFt (convert to m2? usually input is per unit).
        # Assuming inputs are per sqft, need conversion 1 m2 = 10.764 sqft.

        sqft_per_m2 = 10.764
        land_cost = self.project.plot_area_m2 * sqft_per_m2 * self.project.land_cost_sqft
        const_cost = total_bua * sqft_per_m2 * self.project.const_cost_sqft

        total_project_cost = land_cost + const_cost + premium_cost + ancillary_cost

        # Without Sales Price, I cannot calculate Profit. I will return Total Cost for now or 0.
        estimated_profit = 0.0

        return {
            'net_plot_area_m2': net_plot_area,
            'basic_fsi': basic_fsi,
            'premium_fsi': premium_fsi,
            'tdr': tdr,
            'total_fsi_used': total_fsi_coeff, # roughly
            'permissible_fsi_area': permissible_fsi_area,
            'ancillary_area': ancillary_area,
            'total_bua_m2': total_bua,
            'premium_cost': premium_cost,
            'ancillary_cost': ancillary_cost,
            'land_cost': land_cost,
            'construction_cost': const_cost,
            'total_project_cost': total_project_cost,
            'estimated_profit': estimated_profit
        }

    def get_factor(self, name, default):
        for f in self.rules_factors:
            if f.name == name:
                return f.value
        return default
