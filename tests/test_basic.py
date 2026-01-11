import unittest
from app import create_app, db
from app.models import User, Project
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class BasicTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_app_exists(self):
        self.assertFalse(self.app is None)

    def test_user_creation(self):
        u = User(username='test', email='test@example.com')
        u.set_password('cat')
        db.session.add(u)
        db.session.commit()
        self.assertTrue(u.check_password('cat'))
        self.assertFalse(u.check_password('dog'))

    def test_login_page_loads(self):
        # Create a test client
        client = self.app.test_client()
        response = client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Sign In', response.data)

    def test_calculator_logic(self):
        # Setup data
        from app.engine.data_seeder import seed_data
        seed_data() # This populates rules in memory DB

        # Create user & project
        u = User(username='builder', email='b@b.com')
        db.session.add(u)
        db.session.commit()

        p = Project(user_id=u.id,
                    plot_area_m2=1000,
                    road_width=10,
                    jurisdiction='Non-Congested',
                    building_use='Resi',
                    asr_rate=1000)
        db.session.add(p)
        db.session.commit()

        # Call logic
        from app.models import Rule_FSI, Rule_Factors
        from app.engine.calculator import Calculator

        calc = Calculator(p, Rule_FSI.query.all(), Rule_Factors.query.all())
        res = calc.calculate()

        # Verify based on seeded data for Non-Congested 9-12m Road
        # Basic: 1.1, Premium: 0.5, TDR: 0.4 => Total 2.0
        # Net Plot 1000
        # Permissible FSI Area = 2.0 * 1000 = 2000
        # Ancillary (Resi) = 60% of 2000 = 1200
        # Total BUA = 3200

        self.assertAlmostEqual(res['total_fsi_used'], 2.0)
        self.assertAlmostEqual(res['permissible_fsi_area'], 2000)
        self.assertAlmostEqual(res['ancillary_area'], 1200)
        self.assertAlmostEqual(res['total_bua_m2'], 3200)

if __name__ == '__main__':
    unittest.main()
