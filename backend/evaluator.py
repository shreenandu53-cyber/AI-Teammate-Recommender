"""
Evaluation Module for Teammate Recommendation System
Corresponds to Chapter 7.6: Model Training and Evaluation
Computes:
- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- AI-Assisted vs Random Selection Benchmark
"""

from typing import List, Dict, Any
import numpy as np
import random
from .ml_engine import TeammateRecommendationEngine

def evaluate_recommender(
    engine: TeammateRecommendationEngine,
    projects: List[Dict[str, Any]],
    students: List[Dict[str, Any]],
    k_values: List[int] = [3, 5, 10],
    relevance_threshold: float = 0.55
) -> Dict[str, Any]:
    """
    Evaluates recommendation quality across projects and student pool.
    Relevance is determined if composite compatibility >= relevance_threshold
    or candidate covers at least 1 required technical skill and has matching domain interests.
    """
    metrics = {f"P@{k}": [] for k in k_values}
    metrics.update({f"R@{k}": [] for k in k_values})
    mrr_list = []
    skill_coverage_ai = []
    skill_coverage_random = []

    for proj in projects:
        req_skills = [s.lower() for s in proj.get("required_skills", [])]
        if not req_skills:
            continue

        # Ground-truth relevance determination
        all_evals = []
        for s in students:
            res = engine.calculate_compatibility(candidate=s, project=proj)
            is_relevant = (
                res["compatibility_score"] >= relevance_threshold or
                len(res["matched_skills"]) >= max(1, len(req_skills) // 2)
            )
            all_evals.append({
                "student": s,
                "score": res["compatibility_score"],
                "is_relevant": is_relevant,
                "matched_skills": res["matched_skills"]
            })

        total_relevant = sum(1 for e in all_evals if e["is_relevant"])
        if total_relevant == 0:
            continue

        # Sort by model score
        all_evals.sort(key=lambda x: x["score"], reverse=True)

        # Compute MRR
        first_rel_rank = next((idx + 1 for idx, e in enumerate(all_evals) if e["is_relevant"]), 0)
        if first_rel_rank > 0:
            mrr_list.append(1.0 / first_rel_rank)

        # Compute Precision@K and Recall@K
        for k in k_values:
            top_k = all_evals[:k]
            rel_in_k = sum(1 for e in top_k if e["is_relevant"])
            metrics[f"P@{k}"].append(rel_in_k / k)
            metrics[f"R@{k}"].append(rel_in_k / total_relevant)

        # Compare AI top-3 team skill coverage vs Random 3 students
        ai_team = all_evals[:proj.get("preferred_team_size", 4)]
        ai_skills = set()
        for member in ai_team:
            for sk in member["student"].get("technical_skills", []):
                ai_skills.add(sk.lower())
        ai_covered = sum(1 for r in req_skills if any(r in s or s in r for s in ai_skills))
        skill_coverage_ai.append(ai_covered / len(req_skills))

        # Random sample
        rand_team = random.sample(students, min(len(students), proj.get("preferred_team_size", 4)))
        rand_skills = set()
        for member in rand_team:
            for sk in member.get("technical_skills", []):
                rand_skills.add(sk.lower())
        rand_covered = sum(1 for r in req_skills if any(r in s or s in r for s in rand_skills))
        skill_coverage_random.append(rand_covered / len(req_skills))

    results = {
        "evaluation_summary": {
            "num_projects_tested": len(projects),
            "num_students_in_pool": len(students),
            "relevance_threshold": relevance_threshold
        },
        "precision_at_k": {
            f"P@{k}": round(float(np.mean(metrics[f"P@{k}"])), 4) if metrics[f"P@{k}"] else 0.0
            for k in k_values
        },
        "recall_at_k": {
            f"R@{k}": round(float(np.mean(metrics[f"R@{k}"])), 4) if metrics[f"R@{k}"] else 0.0
            for k in k_values
        },
        "mean_reciprocal_rank": round(float(np.mean(mrr_list)), 4) if mrr_list else 0.0,
        "team_coverage_comparison": {
            "ai_assisted_average_coverage": round(float(np.mean(skill_coverage_ai)) * 100, 1) if skill_coverage_ai else 0.0,
            "random_selection_average_coverage": round(float(np.mean(skill_coverage_random)) * 100, 1) if skill_coverage_random else 0.0,
            "improvement_factor": round(
                (float(np.mean(skill_coverage_ai)) / max(float(np.mean(skill_coverage_random)), 0.001)), 2
            ) if skill_coverage_ai and skill_coverage_random else 1.0
        }
    }
    return results
