import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from hosted import main


class TestCalculator(unittest.TestCase):
    data = dict(price=12, area=500, down=50, term=5, rate=0, growth=0, rent=100, cost=200)
    client = TestClient(main.app)

    def test_unavailable(self):
        with patch.object(main, "count_run", side_effect=main.psycopg.OperationalError("private")):
            response = self.client.post("/api/calculate", json=self.data)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.headers["Retry-After"], "5")
            self.assertNotIn("private", response.text)

    def test_response(self):
        with patch.object(main, "count_run", return_value=3) as counter:
            invalid = dict(self.data, term=4)
            self.assertEqual(self.client.post("/api/calculate", json=invalid).status_code, 422)
            counter.assert_not_called()
            r = self.client.post("/api/calculate", json=self.data)
            self.assertEqual(r.status_code, 200)
            counter.assert_called_once()
            rows = dict(r.json()["rows"])
            self.assertEqual(rows["Monthly EMI"], "₹10,000.00")
            self.assertEqual(rows["Monthly cash flow"], "₹-10,100.00")
            self.assertEqual(rows["Year 5 debt"], "₹0.00")

    def test_edges(self):
        from hosted.finance import scenario
        data = dict(price_lakh=12, down_percent=100, annual_percent=12, term_months=60,
                    growth_percent=-100, monthly_rent_rupees=0, monthly_cost_rupees=0)
        self.assertEqual(scenario(**data), (1200000, 0, 0, 0, 0, -1200000))
        data.update(down_percent=50, term_months=240)
        _, payment, _, debt, _, _ = scenario(**data)
        balance = 600000
        for _ in range(60):
            balance = balance * 1.01 - payment
        self.assertAlmostEqual(debt, balance, places=6)
