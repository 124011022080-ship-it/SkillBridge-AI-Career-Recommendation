"""Rule-based career guidance using self-selected skills and MCQ topic accuracy."""

CAREERS = [
    {
        "title": "Software Developer",
        "description": "Build applications, solve programming problems, and maintain software.",
        "skills": ["Python", "Java", "Problem solving", "Data structures", "Git", "Debugging"],
        "topics": ["Python", "Data Structures"],
        "interest_tags": ["Coding", "Building applications", "Problem solving"],
        "roadmap": ["Strengthen one programming language", "Practise data structures and algorithms", "Build 2 small projects", "Learn Git and basic testing"],
    },
    {
        "title": "Web Developer",
        "description": "Create websites and web applications for users and businesses.",
        "skills": ["HTML", "CSS", "JavaScript", "Python", "Git", "Debugging"],
        "topics": ["Web Development", "Python"],
        "interest_tags": ["Coding", "Building websites", "Designing user experiences"],
        "roadmap": ["Learn HTML and CSS fundamentals", "Practise JavaScript and responsive layouts", "Build and publish a portfolio website", "Learn API and Git basics"],
    },
    {
        "title": "Data Analyst",
        "description": "Turn data into insights using spreadsheets, SQL, statistics, and visualizations.",
        "skills": ["SQL", "Python", "Statistics", "Data visualization", "Excel", "Problem solving"],
        "topics": ["SQL", "Python", "Machine Learning"],
        "interest_tags": ["Working with data", "Problem solving", "Research"],
        "roadmap": ["Learn SQL queries", "Practise Python with pandas", "Study basic statistics", "Create 2 dashboards or data projects"],
    },
    {
        "title": "Machine Learning Engineer (beginner pathway)",
        "description": "Develop data-driven models and learn how machine-learning systems are built.",
        "skills": ["Python", "Statistics", "Machine learning", "Data analysis", "Problem solving"],
        "topics": ["Machine Learning", "Python", "Data Structures"],
        "interest_tags": ["Working with data", "Research", "AI and machine learning", "Problem solving"],
        "roadmap": ["Build strong Python foundations", "Learn statistics and linear algebra basics", "Practise data cleaning", "Train and evaluate beginner ML models"],
    },
    {
        "title": "Database / SQL Developer",
        "description": "Design, query, and maintain data stored in relational databases.",
        "skills": ["SQL", "Database design", "Problem solving", "Python", "Data modelling"],
        "topics": ["SQL", "Data Structures"],
        "interest_tags": ["Working with data", "Organizing information", "Problem solving"],
        "roadmap": ["Practise SELECT, JOIN, GROUP BY and subqueries", "Learn keys and normalization", "Design a small database project", "Learn database security and backups"],
    },
    {
        "title": "QA / Software Tester",
        "description": "Check software quality, find defects, and help teams deliver reliable products.",
        "skills": ["Testing", "Attention to detail", "Problem solving", "Python", "Debugging"],
        "topics": ["Python", "Web Development", "Data Structures"],
        "interest_tags": ["Finding and fixing issues", "Problem solving", "Testing software"],
        "roadmap": ["Learn test cases and bug reports", "Understand manual testing", "Practise basic Python testing", "Try browser automation after fundamentals"],
    },
    {
        "title": "UI/UX Designer (tech pathway)",
        "description": "Plan clear, accessible user experiences and design interfaces for digital products.",
        "skills": ["UI/UX", "Creativity", "Communication", "HTML", "CSS", "User research"],
        "topics": ["Web Development"],
        "interest_tags": ["Designing user experiences", "Creativity", "Communication"],
        "roadmap": ["Learn user-centred design basics", "Study wireframes and prototypes", "Create 2 case studies", "Learn accessibility and usability testing"],
    },
]


def recommend_careers(selected_skills, interests, topic_accuracy=None):
    """Return ranked career profiles and transparent match percentages."""
    selected = {s.strip().lower() for s in (selected_skills or []) if s.strip()}
    chosen_interests = {s.strip().lower() for s in (interests or []) if s.strip()}
    topic_accuracy = topic_accuracy or {}
    ranked = []
    for career in CAREERS:
        required = {s.lower() for s in career["skills"]}
        skill_score = len(selected & required) / max(1, len(required))
        interest_set = {s.lower() for s in career["interest_tags"]}
        interest_score = len(chosen_interests & interest_set) / max(1, len(interest_set))
        relevant_topics = career["topics"]
        accuracies = [topic_accuracy[t].get("accuracy", 0) for t in relevant_topics if t in topic_accuracy]
        topic_score = (sum(accuracies) / len(accuracies) / 100) if accuracies else None
        if topic_score is None:
            score = 0.65 * skill_score + 0.35 * interest_score
        else:
            score = 0.50 * skill_score + 0.25 * interest_score + 0.25 * topic_score
        profile = dict(career)
        profile["match"] = round(score * 100)
        profile["matched_skills"] = [s for s in career["skills"] if s.lower() in selected]
        profile["skills_to_build"] = [s for s in career["skills"] if s.lower() not in selected][:4]
        profile["basis"] = "skills + interests + MCQ topic performance" if topic_score is not None else "skills + interests (take MCQs to add performance data)"
        ranked.append(profile)
    return sorted(ranked, key=lambda x: x["match"], reverse=True)
