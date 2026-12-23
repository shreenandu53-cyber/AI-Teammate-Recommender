"""
Seed dataset containing authentic student profiles and sample projects
from Department of Information Science and Engineering,
S.J.C. Institute of Technology, Chikkaballapur.
"""

from typing import List, Dict, Any
from .database import (
    init_db,
    get_student_by_usn,
    create_student,
    create_project,
    add_student_to_team,
    get_all_projects,
    get_all_students
)

STUDENTS_SEED_DATA: List[Dict[str, Any]] = [
    # Core Mini Project Authors
    {
        "usn": "1SJ24IS060",
        "name": "Meghana BN",
        "email": "1sj24is060@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "Django", "Machine Learning", "Scikit-Learn", "REST API", "MySQL"],
        "non_technical_skills": ["Project Management", "Technical Writing", "Problem Solving"],
        "interests": ["Artificial Intelligence", "Recommendation Systems", "Data Science", "Collaborative Filtering"],
        "project_preferences": "Applied Machine Learning & Recommendation Systems for Education",
        "availability_hours_per_week": 18,
        "preferred_role": "Machine Learning Engineer / Team Lead",
        "bio": "5th Sem ISE student passionate about machine learning, recommendation algorithms, and Django backend services.",
        "avatar_seed": "Meghana"
    },
    {
        "usn": "1SJ24IS065",
        "name": "Nandu Shree SM",
        "email": "1sj24is065@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["React.js", "JavaScript", "Tailwind CSS", "HTML5", "CSS3", "Figma"],
        "non_technical_skills": ["UI/UX Design", "Communication", "Team Collaboration"],
        "interests": ["Frontend Engineering", "User Experience Design", "Modern Web Platforms", "Responsive UI"],
        "project_preferences": "Interactive, clean web user interfaces and responsive dashboards",
        "availability_hours_per_week": 16,
        "preferred_role": "Frontend Developer / UI Specialist",
        "bio": "Enthusiastic frontend developer specializing in modern React components, intuitive UI workflows, and Tailwind CSS.",
        "avatar_seed": "Nandu"
    },
    {
        "usn": "1SJ24IS068",
        "name": "Nayana M",
        "email": "1sj24is068@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "Pandas", "NumPy", "Data Preprocessing", "SQL", "Scikit-Learn"],
        "non_technical_skills": ["Analytical Thinking", "Research & Documentation", "Data Presentation"],
        "interests": ["Data Analytics", "Feature Engineering", "Statistical Evaluation", "Information Retrieval"],
        "project_preferences": "Data pipelines, metric evaluation (Precision/Recall), and statistical analysis",
        "availability_hours_per_week": 15,
        "preferred_role": "Data Analyst / Research Specialist",
        "bio": "Focused on empirical data analysis, feature extraction algorithms, and metric benchmarking for software projects.",
        "avatar_seed": "Nayana"
    },
    {
        "usn": "1SJ24IS075",
        "name": "Poorvi N Swamy",
        "email": "1sj24is075@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["MySQL", "Database Design", "Python", "API Integration", "Git", "Software Testing"],
        "non_technical_skills": ["Quality Assurance", "Coordination", "Documentation"],
        "interests": ["Database Architecture", "System Integration", "DevOps & Testing", "Cloud Platforms"],
        "project_preferences": "Relational schema design, API security, and deployment pipelines",
        "availability_hours_per_week": 17,
        "preferred_role": "Database Architect / Backend Support",
        "bio": "Interested in relational database modeling, seamless backend-frontend REST contracts, and system testing.",
        "avatar_seed": "Poorvi"
    },

    # Additional ISE Department Students with diverse profiles
    {
        "usn": "1SJ24IS012",
        "name": "Abhishek Gowda",
        "email": "1sj24is012@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["React.js", "Node.js", "Express", "MongoDB", "TypeScript"],
        "non_technical_skills": ["Agile Methods", "Communication"],
        "interests": ["Full-Stack Development", "MERN Stack", "Real-Time Collaboration"],
        "project_preferences": "High performance full-stack web applications",
        "availability_hours_per_week": 14,
        "preferred_role": "Full Stack Developer",
        "bio": "Full-stack developer experienced in JavaScript/TypeScript ecosystems, real-time websockets, and responsive layouts.",
        "avatar_seed": "Abhishek"
    },
    {
        "usn": "1SJ24IS018",
        "name": "Ananya Sharma",
        "email": "1sj24is018@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "PyTorch", "Computer Vision", "OpenCV", "TensorFlow"],
        "non_technical_skills": ["Critical Thinking", "Research Writing"],
        "interests": ["Deep Learning", "Medical Image Analysis", "Computer Vision"],
        "project_preferences": "AI/Deep learning applications in healthcare and diagnosis",
        "availability_hours_per_week": 20,
        "preferred_role": "Computer Vision Specialist",
        "bio": "Deep learning enthusiast working with Convolutional Neural Networks and medical diagnostic imaging.",
        "avatar_seed": "Ananya"
    },
    {
        "usn": "1SJ24IS023",
        "name": "Chetan Kumar",
        "email": "1sj24is023@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Java", "Spring Boot", "PostgreSQL", "Docker", "Microservices"],
        "non_technical_skills": ["System Architecture", "Leadership"],
        "interests": ["Enterprise Backends", "Cloud Computing", "Distributed Systems"],
        "project_preferences": "Scalable enterprise REST APIs with relational database backends",
        "availability_hours_per_week": 15,
        "preferred_role": "Backend Engineer",
        "bio": "Strong in Java/Spring Boot enterprise backends, relational data integrity, and Dockerized microservices.",
        "avatar_seed": "Chetan"
    },
    {
        "usn": "1SJ24IS031",
        "name": "Divya R",
        "email": "1sj24is031@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Flutter", "Dart", "Firebase", "Mobile App Development", "REST API"],
        "non_technical_skills": ["Creative Thinking", "Time Management"],
        "interests": ["Cross-Platform Mobile Apps", "Firebase Cloud", "Mobile UX"],
        "project_preferences": "Cross-platform mobile apps solving campus or civic problems",
        "availability_hours_per_week": 16,
        "preferred_role": "Mobile App Developer",
        "bio": "Passionate Flutter/Dart developer building smooth Android & iOS applications with cloud synchronization.",
        "avatar_seed": "Divya"
    },
    {
        "usn": "1SJ24IS042",
        "name": "Kiran Prasad",
        "email": "1sj24is042@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "NLP", "HuggingFace", "Transformers", "FastAPI"],
        "non_technical_skills": ["Problem Solving", "Literature Review"],
        "interests": ["Natural Language Processing", "Large Language Models", "Information Extraction"],
        "project_preferences": "NLP text analytics and language understanding systems",
        "availability_hours_per_week": 18,
        "preferred_role": "NLP Engineer",
        "bio": "Working on transformer-based NLP models, sentiment classification, and semantic search.",
        "avatar_seed": "Kiran"
    },
    {
        "usn": "1SJ24IS054",
        "name": "Manoj V",
        "email": "1sj24is054@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["IoT", "Arduino", "ESP32", "Raspberry Pi", "MQTT", "Python"],
        "non_technical_skills": ["Hardware Prototyping", "Teamwork"],
        "interests": ["Internet of Things", "Smart Campus", "Embedded Systems", "Edge AI"],
        "project_preferences": "Hardware sensor integration with cloud monitoring dashboards",
        "availability_hours_per_week": 14,
        "preferred_role": "IoT & Embedded Developer",
        "bio": "Enjoys bridging physical sensor hardware with cloud APIs and real-time telemetry dashboards.",
        "avatar_seed": "Manoj"
    },
    {
        "usn": "1SJ24IS070",
        "name": "Naveen Raj",
        "email": "1sj24is070@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Solidity", "Web3.js", "Ethereum", "Smart Contracts", "React.js"],
        "non_technical_skills": ["Security Analysis", "Presentation"],
        "interests": ["Blockchain Technology", "Decentralized Apps", "Cryptography"],
        "project_preferences": "Verifiable decentralized credentials and blockchain consensus",
        "availability_hours_per_week": 12,
        "preferred_role": "Blockchain Developer",
        "bio": "Exploring smart contracts, EVM development, and tamper-proof verification mechanisms.",
        "avatar_seed": "Naveen"
    },
    {
        "usn": "1SJ24IS077",
        "name": "Pooja Hegde",
        "email": "1sj24is077@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["UI/UX Design", "Figma", "Tailwind CSS", "HTML5", "CSS3", "Design Systems"],
        "non_technical_skills": ["Empathy", "User Research", "Wireframing"],
        "interests": ["Human Computer Interaction", "Accessible Design", "Design Systems"],
        "project_preferences": "Creating modern, intuitive, user-friendly digital experiences",
        "availability_hours_per_week": 15,
        "preferred_role": "UI/UX Designer",
        "bio": "Dedicated designer focused on user research, responsive accessibility, and interactive design systems.",
        "avatar_seed": "Pooja"
    },
    {
        "usn": "1SJ24IS082",
        "name": "Rohan Deshmukh",
        "email": "1sj24is082@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "Flask", "SQL", "Pandas", "Matplotlib", "Data Visualization"],
        "non_technical_skills": ["Documentation", "Statistical Analysis"],
        "interests": ["Data Analytics", "Business Intelligence", "Automated Reporting"],
        "project_preferences": "Data-driven web dashboards and visual analytics tools",
        "availability_hours_per_week": 16,
        "preferred_role": "Data Analyst & Backend Support",
        "bio": "Passionate about turning raw institutional data into actionable charts, graphs, and insights.",
        "avatar_seed": "Rohan"
    },
    {
        "usn": "1SJ24IS091",
        "name": "Sahana K",
        "email": "1sj24is091@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Python", "Django", "PostgreSQL", "REST API", "Tailwind CSS"],
        "non_technical_skills": ["Agile Planning", "Team Communication"],
        "interests": ["Web Application Architecture", "Django Framework", "Database Optimization"],
        "project_preferences": "Robust Django-based web solutions for student and faculty needs",
        "availability_hours_per_week": 18,
        "preferred_role": "Django Full Stack Developer",
        "bio": "Proficient in Django ORM, authentication models, REST APIs, and clean web architecture.",
        "avatar_seed": "Sahana"
    },
    {
        "usn": "1SJ24IS098",
        "name": "Varun Reddy",
        "email": "1sj24is098@sjcit.ac.in",
        "department": "Information Science and Engineering",
        "semester": 5,
        "technical_skills": ["Linux", "Git", "Docker", "AWS", "CI/CD", "Python"],
        "non_technical_skills": ["DevOps Mindset", "Troubleshooting"],
        "interests": ["Cloud Infrastructure", "Site Reliability", "Automated Deployment"],
        "project_preferences": "Containerized multi-service deployment and cloud architectures",
        "availability_hours_per_week": 15,
        "preferred_role": "DevOps & Cloud Engineer",
        "bio": "Specializing in Docker containerization, cloud hosting, automated CI/CD pipelines, and server config.",
        "avatar_seed": "Varun"
    }
]

PROJECTS_SEED_DATA: List[Dict[str, Any]] = [
    {
        "title": "AI-Powered Teammate Recommendation and Selection System",
        "description": "An intelligent academic team formation platform that extracts skills, domain interests, and availability to calculate compatibility scores using TF-IDF and Cosine Similarity, generating balanced and complementary project teams.",
        "domain": "Artificial Intelligence & Recommendation Systems",
        "required_skills": ["Python", "Django", "Scikit-Learn", "React.js", "Tailwind CSS", "MySQL"],
        "preferred_team_size": 4,
        "creator_usn": "1SJ24IS060" # Meghana BN
    },
    {
        "title": "Smart Campus IoT Energy & Water Monitoring Platform",
        "description": "Real-time telemetry and predictive consumption analytics for campus buildings using ESP32 edge sensors, MQTT broker, and an interactive analytics dashboard.",
        "domain": "Internet of Things & Cloud Analytics",
        "required_skills": ["IoT", "ESP32", "Python", "MQTT", "React.js", "Data Visualization"],
        "preferred_team_size": 3,
        "creator_usn": "1SJ24IS054" # Manoj V
    },
    {
        "title": "Decentralized Academic Credential Verification using Blockchain",
        "description": "Tamper-proof verifiable digital certificate issuance and instant employer verification system using Ethereum smart contracts and IPFS storage.",
        "domain": "Blockchain & Cryptography",
        "required_skills": ["Solidity", "Web3.js", "React.js", "Node.js", "Smart Contracts"],
        "preferred_team_size": 3,
        "creator_usn": "1SJ24IS070" # Naveen Raj
    },
    {
        "title": "Automated Healthcare Diagnostic Sorter with Computer Vision",
        "description": "Deep learning diagnostic classifier analyzing medical chest X-rays and MRI scans with explainable Grad-CAM heatmaps for preliminary triage.",
        "domain": "Computer Vision & Healthcare AI",
        "required_skills": ["Python", "PyTorch", "Computer Vision", "OpenCV", "FastAPI"],
        "preferred_team_size": 3,
        "creator_usn": "1SJ24IS018" # Ananya Sharma
    }
]

def seed_database():
    """Populates database with initial student and project data."""
    init_db()

    # Insert students
    usn_to_id = {}
    for student_data in STUDENTS_SEED_DATA:
        existing = get_student_by_usn(student_data["usn"])
        if existing:
            usn_to_id[student_data["usn"]] = existing["id"]
        else:
            new_id = create_student(student_data)
            usn_to_id[student_data["usn"]] = new_id

    # Check if projects already exist
    existing_projects = get_all_projects()
    if not existing_projects:
        for proj in PROJECTS_SEED_DATA:
            creator_usn = proj["creator_usn"]
            creator_id = usn_to_id.get(creator_usn)
            if not creator_id:
                continue

            proj_payload = {
                "title": proj["title"],
                "description": proj["description"],
                "domain": proj["domain"],
                "required_skills": proj["required_skills"],
                "preferred_team_size": proj["preferred_team_size"],
                "creator_id": creator_id
            }
            project_id = create_project(proj_payload)

            # For the main mini project, add the other 3 co-authors to demonstrate an existing active team
            if proj["title"].startswith("AI-Powered Teammate Recommendation"):
                co_authors = ["1SJ24IS065", "1SJ24IS068", "1SJ24IS075"]
                roles = ["Frontend Developer", "Data Analyst", "Database Architect"]
                for usn, role in zip(co_authors, roles):
                    c_id = usn_to_id.get(usn)
                    if c_id:
                        add_student_to_team(project_id, c_id, role)

    print("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_database()
