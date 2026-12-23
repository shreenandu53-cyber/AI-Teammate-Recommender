"""
Integration and API endpoint tests for AI-Powered Teammate Recommendation System
Department of Information Science and Engineering, SJCIT
"""

import unittest
import asyncio
import json
from backend.api import app

async def asgi_request(app, method: str, path: str, query_string: str = "", json_data: dict = None):
    sent = []
    body_bytes = json.dumps(json_data).encode("utf-8") if json_data else b""
    headers = [(b"content-type", b"application/json")] if json_data else []

    scope = {
        "type": "http",
        "method": method,
        "path": path,
        "raw_path": path.encode(),
        "query_string": query_string.encode(),
        "headers": headers
    }

    async def receive():
        return {"type": "http.request", "body": body_bytes, "more_body": False}

    async def send(msg):
        sent.append(msg)

    await app(scope, receive, send)

    status = 500
    headers_dict = {}
    body_chunks = []
    for msg in sent:
        if msg["type"] == "http.response.start":
            status = msg["status"]
            headers_dict = {k.decode(): v.decode() for k, v in msg.get("headers", [])}
        elif msg["type"] == "http.response.body":
            body_chunks.append(msg.get("body", b""))

    raw_body = b"".join(body_chunks).decode("utf-8")
    parsed_json = None
    try:
        parsed_json = json.loads(raw_body)
    except Exception:
        pass

    return status, parsed_json, raw_body

class TestApiEndpoints(unittest.TestCase):
    def test_get_students(self):
        async def run():
            status, data, _ = await asgi_request(app, "GET", "/api/students")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertGreaterEqual(data["count"], 10)
        asyncio.run(run())

    def test_get_projects(self):
        async def run():
            status, data, _ = await asgi_request(app, "GET", "/api/projects")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertGreaterEqual(len(data["projects"]), 1)
        asyncio.run(run())

    def test_project_recommendations(self):
        async def run():
            # Project ID 1: AI-Powered Teammate Recommendation System
            status, data, _ = await asgi_request(app, "GET", "/api/recommendations/project/1")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertIn("recommendations", data)
            self.assertIn("current_team_synergy", data)
            self.assertGreater(len(data["recommendations"]), 0)

            # Check that top candidate has compatibility score breakdown
            top = data["recommendations"][0]
            self.assertIn("compatibility_score", top)
            self.assertIn("breakdown", top)
            self.assertIn("skill_match", top["breakdown"])
            self.assertIn("interest_similarity", top["breakdown"])
        asyncio.run(run())

    def test_peer_recommendations(self):
        async def run():
            status, data, _ = await asgi_request(app, "GET", "/api/recommendations/peer/1")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertIn("recommendations", data)
        asyncio.run(run())

    def test_student_comparator(self):
        async def run():
            status, data, _ = await asgi_request(
                app, "GET", "/api/recommendations/compare", query_string="student_a=1&student_b=2"
            )
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertIn("common_skills", data)
            self.assertIn("compatibility", data)
        asyncio.run(run())

    def test_model_evaluation_benchmark(self):
        async def run():
            status, data, _ = await asgi_request(app, "GET", "/api/recommendations/evaluate")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            results = data["results"]
            self.assertIn("precision_at_k", results)
            self.assertIn("team_coverage_comparison", results)
            self.assertGreaterEqual(results["precision_at_k"]["P@3"], 0.4)
        asyncio.run(run())

    def test_analytics_overview(self):
        async def run():
            status, data, _ = await asgi_request(app, "GET", "/api/analytics/overview")
            self.assertEqual(status, 200)
            self.assertEqual(data["status"], "success")
            self.assertGreaterEqual(data["total_students"], 10)
            self.assertGreaterEqual(data["total_projects"], 1)
        asyncio.run(run())

if __name__ == "__main__":
    unittest.main()
