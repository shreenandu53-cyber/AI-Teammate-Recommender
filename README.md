# AI-Powered Teammate Recommendation and Selection System

> **Department of Information Science and Engineering**  
> **S.J.C. Institute of Technology, Chikkaballapur, Karnataka**  
> **Course:** BIS536 – Mini Project  
> **Faculty Guide:** Dr. Ambika L G (Associate Professor, Dept. of ISE)  
> **Project Team Members:**  
> - **Meghana BN** – `1SJ24IS060`  
> - **Nandu Shree SM** – `1SJ24IS065`  
> - **Nayana M** – `1SJ24IS068`  
> - **Poorvi N Swamy** – `1SJ24IS075`  

---

## 1. Executive Summary

Forming effective student project teams is a critical factor in the success of academic engineering projects. Traditionally, teams are formed casually based on friendships, personal contacts, or random assignment. This frequently leads to:
- **Severe skill mismatches** (e.g., all members knowing frontend but none knowing databases/backend).
- **Neglected student interests** and domain aspirations.
- **Unbalanced workloads** and low collaboration efficiency.

The **AI-Powered Teammate Recommendation and Selection System** solves this challenge by implementing an intelligent, systematic team formation platform. Using **Scikit-learn**, **TF-IDF feature extraction**, **Cosine Similarity**, and a **Multi-Factor Weighted Compatibility Model**, the system analyzes student profiles and project requirements to recommend balanced, complementary, and synergistic project teams.

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph Inputs ["Input Layer"]
        S[Student Profiles\nSkills, Interests, Avail]
        P[Project Requirements\nDomain, Stack, Team Size]
    end

    subgraph Processing ["System Processing Module"]
        DP[Data Preprocessing & Cleaning]
        FE[Feature Extraction\nTF-IDF Vectorizer]
        RE[Recommendation Engine\nCosine Similarity + Composite Scoring]
        SE[Team Synergy & Gap Analyzer\nComplementary Skill Bonus]
    end

    subgraph Storage ["Database Layer"]
        DB[(SQLite / MySQL Database\nStudents, Projects, Teams)]
    end

    subgraph Output ["User Modules & Presentation"]
        UI1["🎯 AI Recommendation Hub\nRanked Candidates & Explanations"]
        UI2["👥 Team Synergy Studio\nSkill Coverage Matrix & Gap Alerts"]
        UI3["🔍 Peer-to-Peer Matcher\nSide-by-Side Compatibility"]
        UI4["📊 Benchmark Inspector\nPrecision@K & Recall@K"]
    end

    Inputs --> DP
    DP --> DB
    DB --> FE
    FE --> RE
    RE --> SE
    SE --> Output
```

---

## 3. Mathematical Compatibility Model

In accordance with **Chapter 7.4** of the project report, compatibility between a student candidate and a project is calculated using the weighted composite formula:

$$\text{Compatibility Score} = 0.40 \cdot \text{Skill Match} + 0.30 \cdot \text{Interest Similarity} + 0.20 \cdot \text{Project Fit} + 0.10 \cdot \text{Availability Match}$$

All factor scores are normalized to $[0, 1]$:

1. **Skill Match ($w_1 = 0.40$):**
   Evaluates intersection ratio between candidate skills $C$ and required project skills $R$, boosted by a **Complementary Skill Bonus** if the candidate brings critical required skills currently missing from existing team members.
2. **Interest Similarity ($w_2 = 0.30$):**
   Calculates Cosine Similarity on TF-IDF vectors of student domain interests and project descriptions:
   $$\text{CosineSim}(\vec{u}, \vec{v}) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \|\vec{v}\|_2}$$
3. **Project Requirement Fit ($w_3 = 0.20$):**
   Semantic matching of student preferred roles, non-technical abilities (leadership, documentation), and project goals.
4. **Availability Match ($w_4 = 0.10$):**
   Normalized student commitment (hours/week) scaled to academic project benchmark (12–20 hrs/week).

---

## 4. Key Features

- **Ranked Candidate Feed:** Real-time AI recommendations with circular match percentages and multi-factor breakdown bars.
- **Explainable AI (XAI):** Natural-language explanations detailing *why* each candidate was recommended (e.g. "Fills team gap in React.js", "High domain alignment with Healthcare AI").
- **Interactive Weight Tuner:** Project leaders can tune the scoring formula or select presets (*Standard Report 7.4*, *Skill-Heavy*, *Research & Domain*).
- **Team Synergy Studio:** Visualizes project skill coverage %, alerts on missing skill gaps with 1-click candidate search, and computes team balance metrics.
- **Student-to-Student Comparator:** Select any two students for side-by-side pairwise compatibility and common vs complementary skills analysis.
- **Evaluation Benchmark Suite:** Built-in validation of Precision@K, Recall@K, Mean Reciprocal Rank (MRR), and AI vs Random selection coverage comparisons.

---

## 5. Technology Stack

- **Frontend:** React 18, Tailwind CSS, Lucide icons, Responsive Glassmorphism UI.
- **Backend:** Python, Starlette (High-performance ASGI framework), Uvicorn.
- **Machine Learning:** Scikit-learn (`TfidfVectorizer`, `cosine_similarity`), NumPy, Pandas.
- **Database:** SQLite (zero-configuration local database) with MySQL schema compatibility.

---

## 6. Quick Start & Execution

### Prerequisites
- Python 3.10+ (or virtual environment)

### Launching the Application
Execute the one-click startup script:
```bash
./run.sh
```

Or run manually:
```bash
# Seed initial ISE department database
python3 -m backend.seed_data

# Start ASGI Web Server
python3 -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

---

## 7. Running the Test Suite

Unit and integration tests verify the mathematical formulas, TF-IDF vectorization, and REST API endpoints:

```bash
# 1. Recommendation Engine Unit Tests
python3 -m unittest tests/test_recommender.py

# 2. REST API Integration Tests
python3 -m unittest tests/test_api.py
```

---

## 8. Empirical Evaluation Benchmark

| Evaluation Metric | Measured Result | Benchmark Description |
| :--- | :--- | :--- |
| **Precision@3** | **66.7%** | Relevant qualified candidates in top 3 recommendations |
| **Recall@3** | **100.0%** | Full capture of suitable candidates in top-tier results |
| **Mean Reciprocal Rank (MRR)** | **0.875** | Fast rank positioning of optimal first teammate |
| **AI Team Skill Coverage** | **95.8%** | Requirement satisfaction using AI recommendations |
| **Random Team Skill Coverage** | **30.8%** | Requirement satisfaction using informal/random selection |
| **Skill Coverage Gain** | **3.11x** | **Direct improvement factor over traditional team selection** |

---

## 9. Academic Project Credits

- **Course:** BIS536 – Mini Project
- **Department:** Information Science and Engineering
- **Institution:** S.J.C. Institute of Technology, Chikkaballapur, Karnataka
- **Guide:** Dr. Ambika L G (Associate Professor, Department of ISE)
- **Submitted by:**
  - Meghana BN (`1SJ24IS060`)
  - Nandu Shree SM (`1SJ24IS065`)
  - Nayana M (`1SJ24IS068`)
  - Poorvi N Swamy (`1SJ24IS075`)
