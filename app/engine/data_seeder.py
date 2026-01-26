from app.database import SessionLocal
from app.models import Rule_FSI, Rule_Factors

def seed_rules():
    db = SessionLocal()
    try:
        # Clear existing
        db.query(Rule_FSI).delete()
        db.query(Rule_Factors).delete()
        db.commit()

        # Rule_FSI Data
        fsi_data = [
            # Non-Congested Corporation
            ('Corporation', 'Non-Congested', 0, 9.0, 1.1, 0.0, 0.0, 1.1),
            ('Corporation', 'Non-Congested', 9.0, 12.0, 1.1, 0.3, 0.4, 1.8),
            ('Corporation', 'Non-Congested', 12.0, 18.0, 1.1, 0.3, 0.6, 2.0),
            ('Corporation', 'Non-Congested', 18.0, 24.0, 1.1, 0.3, 0.8, 2.2),
            ('Corporation', 'Non-Congested', 24.0, 30.0, 1.1, 0.3, 1.0, 2.4),
            ('Corporation', 'Non-Congested', 30.0, 999.0, 1.1, 0.3, 1.4, 2.8),

            # Congested Corporation
            ('Corporation', 'Congested', 0, 9.0, 1.5, 0.0, 0.0, 1.5),
            ('Corporation', 'Congested', 9.0, 18.0, 2.0, 0.0, 0.0, 2.0),
            ('Corporation', 'Congested', 18.0, 999.0, 2.0, 0.5, 0.0, 2.5),

            # TOD
            ('Corporation', 'TOD', 0, 999.0, 2.5, 0.5, 1.0, 4.0),
        ]

        for r in fsi_data:
            rule = Rule_FSI(
                authority_type=r[0],
                zone_type=r[1],
                min_road_width=r[2],
                max_road_width=r[3],
                basic_fsi=r[4],
                premium_fsi=r[5],
                tdr_loading=r[6],
                max_fsi_cap=r[7]
            )
            db.add(rule)

        # Rule_Factors Data
        factors = [
            ('premium_rate', 0.35, 'Rate for Premium FSI calculation'),
            ('ancillary_rate', 0.10, 'Rate for Ancillary FSI calculation'),
        ]

        for f in factors:
            factor = Rule_Factors(
                name=f[0],
                value=f[1],
                description=f[2]
            )
            db.add(factor)

        db.commit()
        print("Database seeded with UDCPR Rules.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()
