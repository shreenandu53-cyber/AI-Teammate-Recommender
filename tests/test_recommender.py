"""
Unit tests for the Recommendation Engine and Mathematical Formulations
AI-Powered Teammate Recommendation and Selection System (BIS536 Mini Project)
"""

import unittest
from backend.ml_engine import TeammateRecommendationEngine
from backend.evaluator import evaluate_recommender

class TestTeammateRecommendationEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TeammateRecommendationEngine(
            weight_skill=0.40,
            weight_interest=0.30,
            weight_project_fit=0.20,
            weight_availability=0.10
        )

        self.sample_project = {
            "id": 1,
            "title": "AI-Powered Teammate Recommendation and Selection System",
            "domain": "Artificial Intelligence",
            "description": "Building machine learning recommendation model with Django and React.",
            "required_skills": ["Python", "Machine Learning", "React.js", "MySQL"],
            "preferred_team_size": 4
        }

        self.candidate_ideal = {
            "id": 101,
            "usn": "1SJ24IS060",
            "name": "Meghana BN",
            "technical_skills": ["Python", "Machine Learning", "Scikit-Learn", "MySQL", "Django"],
            "non_technical_skills": ["Project Management", "Technical Writing"],
            "interests": ["Artificial Intelligence", "Recommendation Systems", "Data Science"],
            "project_preferences": "Applied Machine Learning & Recommendation Systems",
            "availability_hours_per_week": 18,
            "preferred_role": "Machine Learning Engineer",
            "bio": "Passionate about recommendation algorithms and AI."
        }

        self.candidate_low_match = {
            "id": 102,
            "usn": "1SJ24IS999",
            "name": "Test Low Match",
            "technical_skills": ["C++", "Embedded Systems", "Hardware"],
            "non_technical_skills": ["Soldering"],
            "interests": ["Robotics", "Circuit Design"],
            "project_preferences": "Robotics hardware projects only",
            "availability_hours_per_week": 5,
            "preferred_role": "Hardware Engineer",
            "bio": "Only interested in hardware assembly."
        }

    def test_skill_match_calculation(self):
        # Candidate has 3 of 4 required skills: Python, Machine Learning, MySQL
        score, matched, comp = self.engine.compute_skill_match(
            candidate_skills=self.candidate_ideal["technical_skills"],
            required_skills=self.sample_project["required_skills"]
        )
        self.assertGreaterEqual(score, 0.75)
        self.assertIn("python", matched)
        self.assertIn("mysql", matched)

    def test_interest_cosine_similarity(self):
        # Candidate interested in AI vs project domain AI
        high_sim = self.engine.compute_interest_similarity(
            candidate_interests=self.candidate_ideal["interests"],
            candidate_bio=self.candidate_ideal["bio"],
            project_domain=self.sample_project["domain"],
            project_title=self.sample_project["title"],
            project_description=self.sample_project["description"]
        )
        low_sim = self.engine.compute_interest_similarity(
            candidate_interests=self.candidate_low_match["interests"],
            candidate_bio=self.candidate_low_match["bio"],
            project_domain=self.sample_project["domain"],
            project_title=self.sample_project["title"],
            project_description=self.sample_project["description"]
        )
        self.assertGreater(high_sim, low_sim)
        self.assertGreaterEqual(high_sim, 0.60)

    def test_availability_scaling(self):
        # 18 hours/week should yield 1.0 (capped at target 15 hrs)
        score_18 = self.engine.compute_availability_match(18, target_hours=15)
        self.assertEqual(score_18, 1.0)

        # 5 hours/week should yield lower score
        score_5 = self.engine.compute_availability_match(5, target_hours=15)
        self.assertLess(score_5, 0.5)

    def test_composite_formula_weighting(self):
        res_ideal = self.engine.calculate_compatibility(self.candidate_ideal, self.sample_project)
        res_low = self.engine.calculate_compatibility(self.candidate_low_match, self.sample_project)

        # Formula check: Score = 0.40 * Skill + 0.30 * Interest + 0.20 * Fit + 0.10 * Avail
        expected = (
            0.40 * res_ideal["breakdown"]["skill_match"] +
            0.30 * res_ideal["breakdown"]["interest_similarity"] +
            0.20 * res_ideal["breakdown"]["project_requirement_fit"] +
            0.10 * res_ideal["breakdown"]["availability_match"]
        )
        self.assertAlmostEqual(res_ideal["compatibility_score"], round(expected, 4), places=3)
        self.assertGreater(res_ideal["compatibility_score"], res_low["compatibility_score"])

    def test_team_synergy_and_missing_skills(self):
        team = [self.candidate_ideal]
        synergy = self.engine.analyze_team_synergy(self.sample_project, team)

        # React.js is still missing from the team
        self.assertIn("React.js", synergy["missing_skills"])
        self.assertIn("python", synergy["covered_skills"])
        self.assertFalse(synergy["is_complete"])

    def test_complementary_skill_bonus(self):
        existing_team = [self.candidate_ideal] # Covers Python, ML, MySQL
        # React developer candidate
        react_cand = {
            "id": 103,
            "name": "Nandu Shree SM",
            "technical_skills": ["React.js", "Tailwind CSS"],
            "interests": ["Frontend"],
            "availability_hours_per_week": 16
        }

        score, matched, comp = self.engine.compute_skill_match(
            candidate_skills=react_cand["technical_skills"],
            required_skills=self.sample_project["required_skills"],
            existing_team_skills=self.candidate_ideal["technical_skills"]
        )
        self.assertIn("react.js", comp)

if __name__ == "__main__":
    unittest.main()
