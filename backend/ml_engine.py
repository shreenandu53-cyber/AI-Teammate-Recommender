"""
Machine Learning and Similarity-Based Recommendation Engine
For: AI-Powered Teammate Recommendation and Selection System
Department of Information Science and Engineering, SJCIT
Course: BIS536 – Mini Project

Implements:
1. TF-IDF Vectorization for textual skills, interests, and project descriptions.
2. Cosine Similarity computation using Scikit-Learn.
3. Weighted Composite Compatibility Formula (Chapter 7.4):
   Compatibility Score = 0.40 * Skill Match + 0.30 * Interest Similarity + 0.20 * Project Requirement Fit + 0.10 * Availability Match
4. Team Complementarity & Missing Skill Gap Analysis.
5. Explainable AI explanations for every recommendation.
"""

import math
import re
from typing import List, Dict, Any, Tuple, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def normalize_text(text: str) -> str:
    """Normalize skill and interest terms for consistent matching."""
    if not text:
        return ""
    # Replace separators with spaces, lowercase
    cleaned = re.sub(r"[,\-_/\\|]", " ", text.lower())
    return " ".join(cleaned.split())

def stringify_tokens(tokens: List[str]) -> str:
    """Join token list into clean normalized string."""
    return " ".join([normalize_text(t) for t in tokens if t])

class TeammateRecommendationEngine:
    def __init__(
        self,
        weight_skill: float = 0.40,
        weight_interest: float = 0.30,
        weight_project_fit: float = 0.20,
        weight_availability: float = 0.10
    ):
        self.w_skill = weight_skill
        self.w_interest = weight_interest
        self.w_project_fit = weight_project_fit
        self.w_avail = weight_availability

    def compute_skill_match(
        self,
        candidate_skills: List[str],
        required_skills: List[str],
        existing_team_skills: Optional[List[str]] = None
    ) -> Tuple[float, List[str], List[str]]:
        """
        Calculates skill match score between candidate and project requirements,
        with a bonus for covering skills currently missing from the existing team.
        Returns:
            - score (0.0 to 1.0)
            - matched_skills list
            - complementary_skills (skills candidate adds that team lacked)
        """
        if not required_skills:
            return 0.5, [], []

        req_norm = [normalize_text(s) for s in required_skills if s]
        cand_norm = [normalize_text(s) for s in candidate_skills if s]
        team_norm = [normalize_text(s) for s in (existing_team_skills or []) if s]

        matched = []
        for req in req_norm:
            for cand in cand_norm:
                if req in cand or cand in req:
                    matched.append(req)
                    break

        matched_unique = list(set(matched))
        base_coverage = len(matched_unique) / max(len(req_norm), 1)

        # Check complementary coverage (skills that team didn't have before)
        complementary = []
        for req in matched_unique:
            already_covered = any(req in t or t in req for t in team_norm)
            if not already_covered:
                complementary.append(req)

        # Boost score if candidate fills previously missing project skills
        comp_bonus = 0.0
        if len(req_norm) > 0 and len(team_norm) > 0:
            comp_bonus = 0.15 * (len(complementary) / len(req_norm))

        final_skill_score = min(1.0, max(0.0, base_coverage + comp_bonus))
        return round(final_skill_score, 4), matched_unique, complementary

    def compute_interest_similarity(
        self,
        candidate_interests: List[str],
        candidate_bio: str,
        project_domain: str,
        project_title: str,
        project_description: str,
        leader_interests: Optional[List[str]] = None
    ) -> float:
        """
        Calculates domain alignment & TF-IDF Cosine Similarity between candidate's
        interests and the project's domain/description and leader's interests.
        Combines semantic TF-IDF cosine similarity with direct domain keyword overlap.
        """
        cand_text = stringify_tokens(candidate_interests) + " " + normalize_text(candidate_bio)
        proj_text = (
            normalize_text(project_domain) + " " +
            normalize_text(project_title) + " " +
            normalize_text(project_description) + " " +
            stringify_tokens(leader_interests or [])
        )

        if not cand_text.strip() or not proj_text.strip():
            return 0.1

        # 1. Direct domain match bonus
        domain_norm = normalize_text(project_domain)
        domain_tokens = [t for t in domain_norm.split() if len(t) > 2]
        cand_norm = normalize_text(cand_text)
        
        domain_hits = sum(1 for t in domain_tokens if t in cand_norm)
        domain_ratio = domain_hits / max(len(domain_tokens), 1)

        # 2. TF-IDF Cosine Similarity
        tfidf_sim = 0.0
        try:
            vectorizer = TfidfVectorizer(
                token_pattern=r"(?u)\b[\w\.\+\#\-]+\b",
                stop_words="english",
                ngram_range=(1, 2)
            )
            tfidf_matrix = vectorizer.fit_transform([cand_text, proj_text])
            tfidf_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
        except Exception:
            cand_words = set(cand_text.split())
            proj_words = set(proj_text.split())
            overlap = len(cand_words.intersection(proj_words)) / max(len(proj_words), 1)
            tfidf_sim = overlap

        # 3. Blended Interest Score:
        # 60% domain keyword alignment + 40% TF-IDF corpus similarity (amplified)
        blended = (0.60 * domain_ratio) + (0.40 * min(1.0, tfidf_sim * 2.5))
        return round(min(1.0, max(0.1, blended)), 4)

    def compute_project_fit(
        self,
        candidate: Dict[str, Any],
        project: Dict[str, Any]
    ) -> float:
        """
        Evaluates project preference match, role compatibility, and non-technical fit.
        """
        cand_pref = normalize_text(candidate.get("project_preferences", ""))
        cand_role = normalize_text(candidate.get("preferred_role", ""))
        cand_non_tech = stringify_tokens(candidate.get("non_technical_skills", []))

        proj_desc = normalize_text(project.get("description", ""))
        proj_domain = normalize_text(project.get("domain", ""))

        fit_text_cand = f"{cand_pref} {cand_role} {cand_non_tech}"
        fit_text_proj = f"{proj_desc} {proj_domain}"

        if not fit_text_cand.strip():
            return 0.4

        try:
            vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", stop_words="english")
            tfidf = vectorizer.fit_transform([fit_text_cand, fit_text_proj])
            sim = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
            score = 0.30 + 0.70 * sim
            return round(min(1.0, max(0.2, score)), 4)
        except Exception:
            return 0.50

    def compute_availability_match(self, hours_per_week: int, target_hours: int = 15) -> float:
        """
        Evaluates availability:
        Ideal mini-project commitment: 12-20 hours/week.
        Penalizes < 8 hours; max score for >= 15 hours.
        """
        hours = float(hours_per_week or 10)
        if hours <= 0:
            return 0.1
        if hours >= target_hours:
            return 1.0
        # Linear scale from 0.2 to 1.0
        return round(min(1.0, max(0.2, hours / target_hours)), 4)

    def calculate_compatibility(
        self,
        candidate: Dict[str, Any],
        project: Dict[str, Any],
        existing_team_members: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Main compatibility calculation strictly adhering to Chapter 7.4:
        Score = 0.40 * Skill Match + 0.30 * Interest Similarity + 0.20 * Project Requirement Fit + 0.10 * Availability Match
        """
        existing_team = existing_team_members or []
        team_skills = []
        for m in existing_team:
            team_skills.extend(m.get("technical_skills", []))

        leader = existing_team[0] if existing_team else None
        leader_interests = leader.get("interests", []) if leader else []

        # 1. Skill Match (0.40)
        skill_score, matched_skills, complementary_skills = self.compute_skill_match(
            candidate_skills=candidate.get("technical_skills", []),
            required_skills=project.get("required_skills", []),
            existing_team_skills=team_skills
        )

        # 2. Interest Similarity (0.30)
        interest_score = self.compute_interest_similarity(
            candidate_interests=candidate.get("interests", []),
            candidate_bio=candidate.get("bio", ""),
            project_domain=project.get("domain", ""),
            project_title=project.get("title", ""),
            project_description=project.get("description", ""),
            leader_interests=leader_interests
        )

        # 3. Project Requirement Fit (0.20)
        project_fit_score = self.compute_project_fit(candidate, project)

        # 4. Availability Match (0.10)
        avail_score = self.compute_availability_match(
            hours_per_week=candidate.get("availability_hours_per_week", 15)
        )

        # Composite Compatibility Score
        composite_score = (
            (self.w_skill * skill_score) +
            (self.w_interest * interest_score) +
            (self.w_project_fit * project_fit_score) +
            (self.w_avail * avail_score)
        )
        composite_score = round(min(1.0, max(0.0, composite_score)), 4)
        percentage = round(composite_score * 100, 1)

        # Generate explainable reasons
        explanations = []
        if matched_skills:
            explanations.append(f"Satisfies project skills: {', '.join(matched_skills[:3])}")
        if complementary_skills:
            explanations.append(f"Fills missing team competency: {', '.join(complementary_skills)}")
        if interest_score > 0.65:
            explanations.append(f"Strong alignment with domain '{project.get('domain')}'")
        if candidate.get("availability_hours_per_week", 0) >= 15:
            explanations.append(f"High weekly availability ({candidate.get('availability_hours_per_week')} hrs/week)")
        if candidate.get("non_technical_skills"):
            top_nt = candidate.get("non_technical_skills")[:2]
            explanations.append(f"Key soft skills: {', '.join(top_nt)}")

        return {
            "student_id": candidate["id"],
            "usn": candidate["usn"],
            "name": candidate["name"],
            "preferred_role": candidate.get("preferred_role", "Developer"),
            "technical_skills": candidate.get("technical_skills", []),
            "matched_skills": matched_skills,
            "complementary_skills": complementary_skills,
            "compatibility_score": composite_score,
            "compatibility_percentage": percentage,
            "breakdown": {
                "skill_match": round(skill_score, 4),
                "interest_similarity": round(interest_score, 4),
                "project_requirement_fit": round(project_fit_score, 4),
                "availability_match": round(avail_score, 4)
            },
            "weights": {
                "skill": self.w_skill,
                "interest": self.w_interest,
                "project_fit": self.w_project_fit,
                "availability": self.w_avail
            },
            "explanations": explanations
        }

    def recommend_teammates_for_project(
        self,
        project: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        existing_team_members: Optional[List[Dict[str, Any]]] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Ranks all available candidates for a specific project.
        Filters out students already in this team.
        """
        existing_ids = {m["id"] for m in (existing_team_members or [])}
        results = []

        for cand in candidates:
            if cand["id"] in existing_ids:
                continue
            analysis = self.calculate_compatibility(
                candidate=cand,
                project=project,
                existing_team_members=existing_team_members
            )
            results.append(analysis)

        # Sort descending by compatibility score
        results.sort(key=lambda x: x["compatibility_score"], reverse=True)
        return results[:top_k]

    def recommend_peer_teammates(
        self,
        target_student: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Peer-to-peer teammate recommendation:
        Helps an individual student find compatible peers with complementary skills
        and matching interests for joint project ideation.
        """
        dummy_project = {
            "title": f"Collaborative Project with {target_student['name']}",
            "description": target_student.get("project_preferences", "") + " " + target_student.get("bio", ""),
            "domain": target_student.get("interests", ["General Computer Science"])[0] if target_student.get("interests") else "General",
            "required_skills": target_student.get("technical_skills", [])
        }

        results = []
        for cand in candidates:
            if cand["id"] == target_student["id"]:
                continue
            analysis = self.calculate_compatibility(
                candidate=cand,
                project=dummy_project,
                existing_team_members=[target_student]
            )
            results.append(analysis)

        results.sort(key=lambda x: x["compatibility_score"], reverse=True)
        return results[:top_k]

    def analyze_team_synergy(
        self,
        project: Dict[str, Any],
        team_members: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyzes the collective balance and synergy of an assembled team:
        - Skill coverage % of project requirements
        - Missing skill gaps
        - Role distribution (e.g., Frontend, Backend, ML, Design, QA)
        - Average availability
        - Team Balance Index (0-100%)
        """
        req_skills = project.get("required_skills", [])
        req_norm = [normalize_text(s) for s in req_skills]

        covered_skills = {}
        all_team_skills = []
        all_non_tech = []
        roles = {}
        total_avail = 0

        for member in team_members:
            m_skills = [normalize_text(s) for s in member.get("technical_skills", [])]
            all_team_skills.extend(member.get("technical_skills", []))
            all_non_tech.extend(member.get("non_technical_skills", []))
            r = member.get("preferred_role", "Developer")
            roles[r] = roles.get(r, 0) + 1
            total_avail += member.get("availability_hours_per_week", 15)

            for req in req_norm:
                if any(req in s or s in req for s in m_skills):
                    if req not in covered_skills:
                        covered_skills[req] = []
                    covered_skills[req].append(member["name"])

        # Determine missing skills
        missing_skills = [s for s in req_skills if normalize_text(s) not in covered_skills]
        coverage_ratio = len(covered_skills) / max(len(req_skills), 1)

        # Team balance index calculation
        role_diversity = min(1.0, len(roles) / max(len(team_members), 1))
        avg_avail = total_avail / max(len(team_members), 1)
        avail_ratio = min(1.0, avg_avail / 15.0)

        # Synergy formula
        synergy_score = round(
            (0.50 * coverage_ratio) + (0.30 * role_diversity) + (0.20 * avail_ratio),
            4
        )

        return {
            "team_size": len(team_members),
            "preferred_size": project.get("preferred_team_size", 4),
            "is_complete": len(team_members) >= project.get("preferred_team_size", 4),
            "coverage_percentage": round(coverage_ratio * 100, 1),
            "synergy_score": synergy_score,
            "synergy_percentage": round(synergy_score * 100, 1),
            "covered_skills": covered_skills,
            "missing_skills": missing_skills,
            "role_distribution": roles,
            "average_availability_hours": round(avg_avail, 1),
            "collective_technical_skills": list(set(all_team_skills)),
            "collective_soft_skills": list(set(all_non_tech))
        }
