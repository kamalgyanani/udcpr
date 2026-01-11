from app.extensions import db
from app.models import User, Rule_FSI, Rule_Factors

def seed_data():
    # 1. Create Admin User
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@udcpr.com')
        admin.set_password('password')
        db.session.add(admin)
        print("Admin user created.")

    # 2. Create Rules (Example Data)
    if not Rule_FSI.query.first():
        # Non-Congested
        db.session.add(Rule_FSI(min_road=0, max_road=9, jurisdiction='Non-Congested', basic_fsi=1.1, premium_fsi=0.0, tdr_loading=0.0))
        db.session.add(Rule_FSI(min_road=9, max_road=12, jurisdiction='Non-Congested', basic_fsi=1.1, premium_fsi=0.5, tdr_loading=0.4))
        db.session.add(Rule_FSI(min_road=12, max_road=18, jurisdiction='Non-Congested', basic_fsi=1.1, premium_fsi=0.5, tdr_loading=0.65)) # Guessing for example
        db.session.add(Rule_FSI(min_road=18, max_road=24, jurisdiction='Non-Congested', basic_fsi=1.1, premium_fsi=0.5, tdr_loading=0.9))

        # Congested
        db.session.add(Rule_FSI(min_road=0, max_road=9, jurisdiction='Congested', basic_fsi=1.5, premium_fsi=0.0, tdr_loading=0.0))
        db.session.add(Rule_FSI(min_road=9, max_road=100, jurisdiction='Congested', basic_fsi=2.0, premium_fsi=0.0, tdr_loading=0.0)) # Simplified

        print("FSI Rules seeded.")

    # 3. Create Factors
    if not Rule_Factors.query.first():
        db.session.add(Rule_Factors(name='premium_rate', value=0.35, description='Premium FSI Cost Rate'))
        db.session.add(Rule_Factors(name='ancillary_cost_rate', value=0.10, description='Ancillary Area Cost Rate'))
        db.session.add(Rule_Factors(name='labour_cess', value=0.01, description='Labour Cess'))
        print("Factors seeded.")

    db.session.commit()
