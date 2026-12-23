"""
REST API for AI-Powered Teammate Recommendation and Selection System
Built with Starlette ASGI framework, Scikit-learn recommendation engine, and SQLite.
Department of Information Science and Engineering, SJCIT (Course: BIS536)
"""

import json
import os
from typing import Dict, Any
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, HTMLResponse, FileResponse
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from .database import (
    init_db,
    get_all_students,
    get_student_by_id,
    create_student,
    update_student,
    get_all_projects,
    get_project_by_id,
    create_project,
    get_team_for_project,
    add_student_to_team,
    remove_student_from_team
)
from .ml_engine import TeammateRecommendationEngine
from .evaluator import evaluate_recommender

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")

# Helper to parse JSON body
async def get_json_body(request: Request) -> Dict[str, Any]:
    try:
        return await request.json()
    except Exception:
        return {}

# ----------------- Student API Handlers -----------------

async def api_get_students(request: Request) -> JSONResponse:
    available_only = request.query_params.get("available_only", "false").lower() == "true"
    search = request.query_params.get("search", "").strip().lower()
    skill_filter = request.query_params.get("skill", "").strip().lower()

    students = get_all_students(available_only=available_only)

    if search:
        students = [
            s for s in students
            if search in s["name"].lower() or search in s["usn"].lower() or search in s.get("preferred_role", "").lower()
        ]

    if skill_filter:
        students = [
            s for s in students
            if any(skill_filter in sk.lower() for sk in s.get("technical_skills", []))
        ]

    return JSONResponse({"status": "success", "count": len(students), "students": students})

async def api_get_student_detail(request: Request) -> JSONResponse:
    student_id = int(request.path_params["student_id"])
    student = get_student_by_id(student_id)
    if not student:
        return JSONResponse({"status": "error", "message": "Student not found"}, status_code=404)
    return JSONResponse({"status": "success", "student": student})

async def api_create_student(request: Request) -> JSONResponse:
    data = await get_json_body(request)
    required = ["usn", "name", "email"]
    for field in required:
        if not data.get(field):
            return JSONResponse({"status": "error", "message": f"Missing required field: {field}"}, status_code=400)

    try:
        new_id = create_student(data)
        student = get_student_by_id(new_id)
        return JSONResponse({"status": "success", "message": "Student profile created", "student": student}, status_code=201)
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

async def api_update_student(request: Request) -> JSONResponse:
    student_id = int(request.path_params["student_id"])
    data = await get_json_body(request)
    existing = get_student_by_id(student_id)
    if not existing:
        return JSONResponse({"status": "error", "message": "Student not found"}, status_code=404)

    update_student(student_id, data)
    updated = get_student_by_id(student_id)
    return JSONResponse({"status": "success", "message": "Profile updated", "student": updated})

# ----------------- Project API Handlers -----------------

async def api_get_projects(request: Request) -> JSONResponse:
    projects = get_all_projects()
    return JSONResponse({"status": "success", "count": len(projects), "projects": projects})

async def api_get_project_detail(request: Request) -> JSONResponse:
    project_id = int(request.path_params["project_id"])
    project = get_project_by_id(project_id)
    if not project:
        return JSONResponse({"status": "error", "message": "Project not found"}, status_code=404)

    team = get_team_for_project(project_id)
    engine = TeammateRecommendationEngine()
    synergy = engine.analyze_team_synergy(project, team["members"] if team else [])

    return JSONResponse({
        "status": "success",
        "project": project,
        "team": team,
        "synergy": synergy
    })

async def api_create_project(request: Request) -> JSONResponse:
    data = await get_json_body(request)
    required = ["title", "description", "creator_id"]
    for field in required:
        if not data.get(field):
            return JSONResponse({"status": "error", "message": f"Missing required field: {field}"}, status_code=400)

    try:
        project_id = create_project(data)
        project = get_project_by_id(project_id)
        return JSONResponse({"status": "success", "message": "Project registered successfully", "project": project}, status_code=201)
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

# ----------------- Recommendation API Handlers -----------------

def parse_engine_from_request(request: Request) -> TeammateRecommendationEngine:
    w_skill = float(request.query_params.get("w_skill", 0.40))
    w_interest = float(request.query_params.get("w_interest", 0.30))
    w_project_fit = float(request.query_params.get("w_project_fit", 0.20))
    w_avail = float(request.query_params.get("w_avail", 0.10))

    # Normalize weights if sum is not zero
    total = w_skill + w_interest + w_project_fit + w_avail
    if total > 0:
        w_skill /= total
        w_interest /= total
        w_project_fit /= total
        w_avail /= total

    return TeammateRecommendationEngine(
        weight_skill=w_skill,
        weight_interest=w_interest,
        weight_project_fit=w_project_fit,
        weight_availability=w_avail
    )

async def api_recommend_for_project(request: Request) -> JSONResponse:
    project_id = int(request.path_params["project_id"])
    top_k = int(request.query_params.get("top_k", 10))
    available_only = request.query_params.get("available_only", "false").lower() == "true"

    project = get_project_by_id(project_id)
    if not project:
        return JSONResponse({"status": "error", "message": "Project not found"}, status_code=404)

    team = get_team_for_project(project_id)
    existing_members = team["members"] if team else []

    students = get_all_students(available_only=available_only)
    engine = parse_engine_from_request(request)

    recommendations = engine.recommend_teammates_for_project(
        project=project,
        candidates=students,
        existing_team_members=existing_members,
        top_k=top_k
    )

    synergy = engine.analyze_team_synergy(project, existing_members)

    return JSONResponse({
        "status": "success",
        "project_id": project_id,
        "project_title": project["title"],
        "required_skills": project.get("required_skills", []),
        "weights_used": {
            "skill_match": engine.w_skill,
            "interest_similarity": engine.w_interest,
            "project_fit": engine.w_project_fit,
            "availability": engine.w_avail
        },
        "current_team_synergy": synergy,
        "recommendations": recommendations
    })

async def api_recommend_peer_teammates(request: Request) -> JSONResponse:
    student_id = int(request.path_params["student_id"])
    top_k = int(request.query_params.get("top_k", 10))

    target_student = get_student_by_id(student_id)
    if not target_student:
        return JSONResponse({"status": "error", "message": "Student not found"}, status_code=404)

    students = get_all_students(available_only=False)
    engine = parse_engine_from_request(request)

    recommendations = engine.recommend_peer_teammates(
        target_student=target_student,
        candidates=students,
        top_k=top_k
    )

    return JSONResponse({
        "status": "success",
        "student": target_student,
        "recommendations": recommendations
    })

async def api_compare_students(request: Request) -> JSONResponse:
    student_a_id = int(request.query_params.get("student_a", 0))
    student_b_id = int(request.query_params.get("student_b", 0))

    s_a = get_student_by_id(student_a_id)
    s_b = get_student_by_id(student_b_id)

    if not s_a or not s_b:
        return JSONResponse({"status": "error", "message": "One or both students not found"}, status_code=404)

    engine = parse_engine_from_request(request)
    # Check compatibility from B to A's profile
    res_b = engine.calculate_compatibility(
        candidate=s_b,
        project={
            "title": f"Collaboration with {s_a['name']}",
            "domain": s_a.get("interests", ["General"])[0] if s_a.get("interests") else "General",
            "description": s_a.get("bio", "") + " " + s_a.get("project_preferences", ""),
            "required_skills": s_a.get("technical_skills", [])
        },
        existing_team_members=[s_a]
    )

    common_skills = list(set([s.lower() for s in s_a.get("technical_skills", [])]).intersection(
        set([s.lower() for s in s_b.get("technical_skills", [])])
    ))
    common_interests = list(set([i.lower() for i in s_a.get("interests", [])]).intersection(
        set([i.lower() for i in s_b.get("interests", [])])
    ))

    return JSONResponse({
        "status": "success",
        "student_a": s_a,
        "student_b": s_b,
        "compatibility": res_b,
        "common_skills": common_skills,
        "common_interests": common_interests
    })

async def api_evaluate(request: Request) -> JSONResponse:
    projects = get_all_projects()
    students = get_all_students()
    engine = parse_engine_from_request(request)
    results = evaluate_recommender(engine, projects, students)
    return JSONResponse({"status": "success", "results": results})

# ----------------- Team Management API Handlers -----------------

async def api_add_team_member(request: Request) -> JSONResponse:
    project_id = int(request.path_params["project_id"])
    data = await get_json_body(request)
    student_id = data.get("student_id")
    role = data.get("role", "Team Member")

    if not student_id:
        return JSONResponse({"status": "error", "message": "student_id is required"}, status_code=400)

    success = add_student_to_team(project_id, int(student_id), role)
    if not success:
        return JSONResponse({"status": "error", "message": "Failed to add member to team"}, status_code=400)

    team = get_team_for_project(project_id)
    return JSONResponse({"status": "success", "message": "Student added to team successfully", "team": team})

async def api_remove_team_member(request: Request) -> JSONResponse:
    project_id = int(request.path_params["project_id"])
    data = await get_json_body(request)
    student_id = data.get("student_id")

    if not student_id:
        return JSONResponse({"status": "error", "message": "student_id is required"}, status_code=400)

    success = remove_student_from_team(project_id, int(student_id))
    if not success:
        return JSONResponse({"status": "error", "message": "Cannot remove member or member is team leader"}, status_code=400)

    team = get_team_for_project(project_id)
    return JSONResponse({"status": "success", "message": "Member removed from team", "team": team})

# ----------------- Analytics Overview API Handler -----------------

async def api_analytics_overview(request: Request) -> JSONResponse:
    students = get_all_students()
    projects = get_all_projects()

    skill_counts = {}
    interest_counts = {}
    teamed_count = 0

    for s in students:
        if s.get("team_id"):
            teamed_count += 1
        for sk in s.get("technical_skills", []):
            sk_clean = sk.strip()
            skill_counts[sk_clean] = skill_counts.get(sk_clean, 0) + 1
        for it in s.get("interests", []):
            it_clean = it.strip()
            interest_counts[it_clean] = interest_counts.get(it_clean, 0) + 1

    sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    sorted_interests = sorted(interest_counts.items(), key=lambda x: x[1], reverse=True)[:8]

    return JSONResponse({
        "status": "success",
        "total_students": len(students),
        "total_projects": len(projects),
        "teamed_students": teamed_count,
        "available_students": len(students) - teamed_count,
        "top_technical_skills": [{"name": k, "count": v} for k, v in sorted_skills],
        "top_interest_domains": [{"name": k, "count": v} for k, v in sorted_interests]
    })

# ----------------- App Lifecycle & Routing -----------------

async def index_page(request: Request):
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return HTMLResponse("<h1>AI Teammate Recommendation System</h1><p>Frontend loading...</p>")

routes = [
    Route("/", endpoint=index_page),
    # Student Routes
    Route("/api/students", endpoint=api_get_students, methods=["GET"]),
    Route("/api/students", endpoint=api_create_student, methods=["POST"]),
    Route("/api/students/{student_id:int}", endpoint=api_get_student_detail, methods=["GET"]),
    Route("/api/students/{student_id:int}", endpoint=api_update_student, methods=["PUT"]),
    # Project Routes
    Route("/api/projects", endpoint=api_get_projects, methods=["GET"]),
    Route("/api/projects", endpoint=api_create_project, methods=["POST"]),
    Route("/api/projects/{project_id:int}", endpoint=api_get_project_detail, methods=["GET"]),
    Route("/api/projects/{project_id:int}/team/add", endpoint=api_add_team_member, methods=["POST"]),
    Route("/api/projects/{project_id:int}/team/remove", endpoint=api_remove_team_member, methods=["POST"]),
    # Recommendation Routes
    Route("/api/recommendations/project/{project_id:int}", endpoint=api_recommend_for_project, methods=["GET"]),
    Route("/api/recommendations/peer/{student_id:int}", endpoint=api_recommend_peer_teammates, methods=["GET"]),
    Route("/api/recommendations/compare", endpoint=api_compare_students, methods=["GET"]),
    Route("/api/recommendations/evaluate", endpoint=api_evaluate, methods=["GET"]),
    # Analytics Route
    Route("/api/analytics/overview", endpoint=api_analytics_overview, methods=["GET"]),
    # Static files mount
    Mount("/static", app=StaticFiles(directory=STATIC_DIR), name="static")
]

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

middleware = [
    Middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
]

app = Starlette(debug=True, routes=routes, middleware=middleware, lifespan=lifespan)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.api:app", host="127.0.0.1", port=8000, reload=True)
