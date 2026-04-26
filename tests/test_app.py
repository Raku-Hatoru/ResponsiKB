import unittest

from app import create_app
from systems.expert_system import analyze_case
from systems.fuzzy_system import assess_fever


class AppTestCase(unittest.TestCase):
    def setUp(self):
        app = create_app()
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_homepage_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"NadiKecil", response.data)

    def test_expert_route_returns_diagnosis(self):
        response = self.client.post(
            "/pakar",
            data={
                "age_months": 10,
                "symptoms": ["rash", "high_fever", "cough", "runny_nose", "red_eyes"],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Campak", response.data)

    def test_analyze_case_prefers_rsv_pattern(self):
        result = analyze_case(
            age_months=5,
            selected_symptoms={"cough", "runny_nose", "wheezing", "breathing_difficulty", "poor_feeding"},
        )
        self.assertTrue(result["diagnoses"])
        self.assertEqual(result["diagnoses"][0]["name"], "RSV / Bronkiolitis")

    def test_fuzzy_route_renders_score(self):
        response = self.client.post(
            "/fuzzy",
            data={
                "age_months": 2,
                "temperature_c": 38.6,
                "duration_hours": 16,
                "condition_score": 6,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Skor akhir", response.data)

    def test_fuzzy_marks_young_infant_fever_as_critical(self):
        result = assess_fever(
            age_months=2,
            temperature_c=38.4,
            duration_hours=8,
            condition_score=3,
        )
        self.assertEqual(result["severity_key"], "kritis")
        self.assertGreaterEqual(result["final_score"], 90)


if __name__ == "__main__":
    unittest.main()
