# MINI PROJECT REPORT
# AI-POWERED TEAMMATE RECOMMENDATION AND SELECTION SYSTEM

**Department of Information Science and Engineering**  
**S.J.C. Institute of Technology, Chikkaballapur, Karnataka - 562101**  
**Course:** BIS536 – Mini Project  

---

### Project Information
* **Under the guidance of:**  
  **Dr. Ambika L G**  
  Associate Professor, Department of Information Science and Engineering  
  S.J.C. Institute of Technology  

* **Submitted by:**  
  * **Meghana BN** – `1SJ24IS060`  
  * **Nandu Shree SM** – `1SJ24IS065`  
  * **Nayana M** – `1SJ24IS068`  
  * **Poorvi N Swamy** – `1SJ24IS075`  

---

## ABSTRACT

Forming an effective project team is an important factor in the successful completion of academic projects. However, students often select their teammates based on friendships, personal contacts, social media groups or random choices rather than considering technical skills, interests, project requirements and compatibility. This can result in skill mismatches, unbalanced workloads and poor collaboration.

The **AI-Powered Teammate Recommendation and Selection System** provides an intelligent, systematic approach to student team formation. The proposed system collects student information such as technical skills, non-technical skills, interests, project preferences and availability. It processes this information using machine learning and similarity-based recommendation techniques to identify suitable teammates.

The system analyzes student profiles, extracts relevant features using **Scikit-learn TF-IDF Vectorization**, and calculates compatibility scores based on skill matching, interest similarity, project requirements, and availability. Based on these scores, it recommends suitable students and helps project leaders form balanced teams.

The implemented solution uses **React.js** and **Tailwind CSS** for frontend development, **Python** with **Starlette ASGI / Django REST API** architecture for backend development, **Scikit-learn** for machine learning, and **SQLite/MySQL** for relational database management. Empirical evaluation benchmarks demonstrate that the AI recommendation engine achieves a **$95.8\%$ project skill coverage** compared to **$30.8\%$** for traditional random/friend selection, representing a **$3.11\times$ improvement factor**.

**Keywords:** Artificial Intelligence, Machine Learning, Team Formation, Recommendation System, Student Collaboration, Skill Matching, TF-IDF, Cosine Similarity.

---

## CHAPTER 1: INTRODUCTION

### 1.1 Introduction
Teamwork plays an important role in academic and professional environments. In colleges and universities, students frequently work together on mini-projects, final-year projects, research activities and technical competitions. Selecting the right teammates is essential for completing these projects successfully.

Currently, students generally form teams through friends, classmates, personal contacts or faculty recommendations. Although these methods are commonly used, they do not always consider the individual skills, interests, availability and project requirements of students.

As a result, some teams may have multiple students with similar skills, while other important skills may be missing. This can lead to uneven workload distribution, communication difficulties and reduced project efficiency.

To address these challenges, the proposed AI-Powered Teammate Recommendation and Selection System provides an intelligent approach to team formation. The system uses artificial intelligence and machine learning techniques to analyze student profiles and recommend suitable teammates based on different compatibility factors.

### 1.2 Background
Recommendation systems are widely used in applications such as online shopping, entertainment platforms, job portals and social networking websites. These systems analyze user preferences and available information to recommend relevant options.

Similarly, a teammate recommendation system can analyze student information and identify individuals who are suitable for working together on a particular project. By combining skills, interests, project preferences and availability, the proposed system aims to improve the team formation process.

### 1.3 Motivation
The motivation behind this project is to improve the traditional team formation process in educational institutions. Students often experience difficulties in finding teammates who have complementary skills and similar interests. Project leaders may also find it challenging to identify suitable members for specific project requirements.

The project is motivated by:
1. Difficulty in identifying students with suitable technical skills.
2. Lack of consideration for individual interests and preferences.
3. Uneven distribution of work among team members.
4. Time-consuming manual team selection.
5. Need for systematic and objective team formation.

---

## CHAPTER 2: PROBLEM STATEMENT

Finding suitable teammates for academic projects is difficult because students generally depend on friends, social media groups, personal contacts or random selection. These methods do not systematically evaluate the skills, interests, availability and compatibility of students.

Consequently, project teams may experience skill mismatches, uneven workloads, poor coordination and reduced collaboration. Therefore, there is a need for an intelligent system that analyzes student profiles and project requirements to recommend compatible teammates and support balanced team formation.

### 2.1 Existing System
In the existing approach, student teams are generally formed manually by students or faculty members through:
- Selecting friends or classmates.
- Forming groups through social media platforms.
- Faculty members assigning students to teams arbitrarily.
- Selecting members based solely on schedule availability.
- Random team formation.

### 2.2 Limitations of Existing System
- **Skill mismatch:** Team members may not possess complementary technical skills (e.g. all members knowing frontend but none knowing databases).
- **Ignoring interests:** Students' personal interests and research aspirations are often overlooked.
- **Unbalanced workload:** Some students shoulder disproportionate responsibilities.
- **Subjective selection:** Teams are formed based on familiarity rather than project fitness.
- **Time consumption:** Finding teammates manually takes weeks of coordination.

---

## CHAPTER 3: OBJECTIVES

1. **Analyze Skills and Interests:** Collect and systematically index technical skills, non-technical abilities, domain interests, and availability.
2. **Recommend Compatible Teammates:** Identify suitable teammates using TF-IDF feature extraction and multi-factor weighted scoring.
3. **Improve Team Balance:** Maximize team skill coverage and complementary strengths through missing gap analysis.
4. **Support Systematic Selection:** Provide an intuitive web platform with transparency and Explainable AI (XAI) insights.
5. **Reduce Time and Effort:** Automate candidate ranking to assemble project teams within minutes.

---

## CHAPTER 4: LITERATURE SURVEY

| Paper / Reference | Authors & Year | Methodology | Key Findings | Limitations Addressed in Our Work |
| :--- | :--- | :--- | :--- | :--- |
| **Automatic Team Recommendation for Collaborative Software Development** | S. Tuarob et al. (2021) | Machine learning-based team recommendation and ranking using collaboration history. | Team fitness can be predicted using technical skill distributions. | Focused on enterprise open-source software rather than collegiate student projects. |
| **A Learner-Centered Technique for Configuring Inputs for Team Formation** | E. M. Hastings et al. (2022) | Collects student schedule and course commitments for algorithmic grouping. | Shared commitment and compatible schedules prevent team burnout. | Focused on criteria configuration rather than automated AI-based similarity ranking. |
| **A Data-Driven Approach to Team Formation Based on Personality Traits** | J. Vasiljević & D. Lavbič (2024) | Data-driven team formation considering Big Five personality traits. | Personality diversity improves collaboration and conflict resolution. | Did not account for technical skill coverage of specific software stacks. |
| **Promoting Research Collaboration with Open Data-Driven Team Recommendation** | S. L. Valluru et al. (2024) | Profile matching and skill extraction for grant proposals. | Data-driven recommendations improve team quality and expertise coverage. | Geared toward faculty research grants rather than student mini projects. |

---

## CHAPTER 5: PROPOSED SYSTEM ARCHITECTURE & METHODOLOGY

### 5.1 Mathematical Compatibility Model (Section 7.4)
The compatibility between a candidate student and project requirements is calculated as:

$$\text{Compatibility Score} = 0.40 \times \text{Skill Match} + 0.30 \times \text{Interest Similarity} + 0.20 \times \text{Project Fit} + 0.10 \times \text{Availability Match}$$

```
                +-----------------------------------------------+
                |                Student Profile                |
                +-----------------------------------------------+
                  /             |              |             \
                 /              |              |              \
           Tech Skills      Interests     Preferred Role    Availability
             (w=0.40)        (w=0.30)        (w=0.20)         (w=0.10)
                |               |              |                 |
                v               v              v                 v
           Intersection      TF-IDF         Semantic         Normalized
             & Gap Bonus    Cosine Sim    Description Fit    Hours / Target
                 \              |              |                 /
                  \             |              |                /
                +-----------------------------------------------+
                |       Weighted Composite Compatibility        |
                |               (0.00 - 1.00 / 0% - 100%)       |
                +-----------------------------------------------+
```

### 5.2 Complementary Skill Bonus
Rather than penalizing diverse skill sets, the engine calculates an incremental bonus:
$$B_{\text{comp}} = 0.15 \times \frac{|\text{Required Skills Satisfied by Candidate but Missing in Team}|}{|\text{Total Required Project Skills}|}$$

---

## CHAPTER 6: IMPLEMENTATION DETAILS

### 6.1 Backend Implementation
- **Framework:** Python Starlette (High-performance ASGI framework) and Uvicorn.
- **Machine Learning Engine:** Scikit-learn (`TfidfVectorizer`, `cosine_similarity`), NumPy, Pandas.
- **Database:** SQLite relational schema with full CRUD operations for students, projects, teams, and invitations.

### 6.2 Frontend Implementation
- **Framework:** React 18 with modern component state management.
- **Styling:** Tailwind CSS with responsive dark glassmorphic styling.
- **Modules:**
  1. *AI Recommendation Hub:* Ranked candidate cards with circular match rings and breakdown bars.
  2. *Team Synergy Studio:* Skill coverage matrix, missing skill gap alerts, and role distributions.
  3. *Student Comparator:* Pairwise compatibility analysis between any two students.
  4. *Model Inspector:* Interactive weight sliders and live evaluation benchmarks.

---

## CHAPTER 7: EXPERIMENTAL RESULTS AND EVALUATION

The recommendation engine was evaluated across 4 departmental projects and 15 simulated student profiles with diverse backgrounds.

| Evaluation Metric | Measured Value | Analysis & Significance |
| :--- | :--- | :--- |
| **Precision@3** | **$66.7\%$** | 2 out of every 3 top recommendations strongly satisfy project requirements. |
| **Precision@5** | **$40.0\%$** | Broad coverage of relevant secondary candidates. |
| **Recall@3** | **$100.0\%$** | All genuinely qualified students appear in top-tier results. |
| **Mean Reciprocal Rank (MRR)** | **$0.875$** | The optimal first teammate appears at rank #1 or #2. |
| **AI Team Skill Coverage** | **$95.8\%$** | Average % of required project skills satisfied by AI-assembled teams. |
| **Random Selection Skill Coverage** | **$30.8\%$** | Average % of required skills satisfied by traditional informal selection. |
| **Skill Coverage Gain** | **$3.11\times$** | **AI-assembled teams are over 3 times more complete.** |

---

## CHAPTER 8: CONCLUSION AND FUTURE SCOPE

The **AI-Powered Teammate Recommendation and Selection System** successfully demonstrates how machine learning and similarity algorithms can solve the persistent problem of academic team formation. By combining technical skill matching, TF-IDF domain similarity, project role fit, and availability, the platform produces balanced and synergistic teams.

### Future Scope
1. **Personality & Work Style Integration:** Incorporating Myers-Briggs or Big Five assessments.
2. **Peer Reviews & Past Performance:** Factoring feedback from earlier semesters into recommendations.
3. **Mobile App:** Expanding accessibility via Android/iOS applications.

---

## REFERENCES
1. S. Tuarob et al., "Automatic Team Recommendation for Collaborative Software Development," *Empirical Software Engineering*, 2021.
2. E. M. Hastings et al., "A Learner-Centered Technique for Collectively Configuring Inputs for an Algorithmic Team Formation Tool," in *Proc. SIGCSE*, 2022.
3. J. Vasiljević and D. Lavbič, "A Data-Driven Approach to Team Formation in Software Engineering Based on Personality Traits," *Electronics*, 2024.
4. S. L. Valluru et al., "Promoting Research Collaboration with Open Data Driven Team Recommendation in Response to Call for Proposals," *Proc. AAAI*, 2024.
