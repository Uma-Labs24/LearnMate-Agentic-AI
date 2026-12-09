"""
Skill Assessment Agent
Analyzes existing skills, identifies strengths and gaps, determines learning level.
"""

import json
from services.granite_service import call_granite_json, is_connected

SKILL_LEVELS = {
    'beginner': {'min': 0, 'max': 3, 'label': 'Beginner 🌱'},
    'intermediate': {'min': 4, 'max': 6, 'label': 'Intermediate 🔧'},
    'advanced': {'min': 7, 'max': 10, 'label': 'Advanced 🚀'}
}

# Demo knowledge base for offline skill assessment
SKILL_KNOWLEDGE_BASE = {
    'python': {'category': 'programming', 'weight': 3},
    'java': {'category': 'programming', 'weight': 3},
    'javascript': {'category': 'web', 'weight': 3},
    'html': {'category': 'web', 'weight': 1},
    'css': {'category': 'web', 'weight': 1},
    'react': {'category': 'web', 'weight': 2},
    'node.js': {'category': 'web', 'weight': 2},
    'sql': {'category': 'database', 'weight': 2},
    'mysql': {'category': 'database', 'weight': 2},
    'mongodb': {'category': 'database', 'weight': 2},
    'machine learning': {'category': 'ai_ml', 'weight': 4},
    'deep learning': {'category': 'ai_ml', 'weight': 4},
    'tensorflow': {'category': 'ai_ml', 'weight': 3},
    'pytorch': {'category': 'ai_ml', 'weight': 3},
    'pandas': {'category': 'data_science', 'weight': 2},
    'numpy': {'category': 'data_science', 'weight': 2},
    'git': {'category': 'tools', 'weight': 1},
    'docker': {'category': 'devops', 'weight': 2},
    'aws': {'category': 'cloud', 'weight': 3},
    'linux': {'category': 'os', 'weight': 2},
    'c++': {'category': 'programming', 'weight': 3},
    'c': {'category': 'programming', 'weight': 2},
    'flutter': {'category': 'mobile', 'weight': 2},
    'kotlin': {'category': 'mobile', 'weight': 2},
    'swift': {'category': 'mobile', 'weight': 2},
}


def assess_skills(profile: dict) -> dict:
    """
    Perform a full skill assessment for a student.
    Returns structured assessment with strengths, gaps, level, and suggestions.
    """
    if is_connected():
        return _ai_assessment(profile)
    return _demo_assessment(profile)


def _ai_assessment(profile: dict) -> dict:
    """AI-powered skill assessment using IBM Granite."""
    skills_list = [s if isinstance(s, str) else s.get('name', '') for s in profile.get('skills', [])]

    prompt = f"""You are an expert skill assessor and educational consultant. Analyze this student's skills for their career goal.

Student Profile:
- Career Goal: {profile.get('career_goal', 'Software Developer')}
- Education Level: {profile.get('education_level', 'undergraduate')}
- Current Skills: {', '.join(skills_list) if skills_list else 'None listed'}
- Branch: {profile.get('branch', 'Computer Science')}
- Daily Study Hours: {profile.get('daily_study_hours', 1.0)}

Provide a comprehensive skill assessment as JSON:
{{
  "overall_level": "beginner|intermediate|advanced",
  "level_description": "Brief explanation of their overall level",
  "strengths": [
    {{"skill": "skill name", "level": "beginner|intermediate|advanced", "note": "why it's a strength"}}
  ],
  "skill_gaps": [
    {{"skill": "missing skill", "priority": "high|medium|low", "reason": "why they need this"}}
  ],
  "improvement_suggestions": [
    "Actionable suggestion 1",
    "Actionable suggestion 2",
    "Actionable suggestion 3"
  ],
  "estimated_time_to_goal": "e.g. 6-9 months",
  "readiness_percentage": integer 0-100
}}

Respond with only valid JSON:"""

    result = call_granite_json(prompt, max_tokens=800)

    if result['success'] and result.get('data') and isinstance(result['data'], dict):
        assessment = result['data']
        assessment['ai_mode'] = result['mode']
        return assessment

    # AI call succeeded but couldn't parse JSON — fall back to demo
    return _demo_assessment(profile)


def _demo_assessment(profile: dict) -> dict:
    """Rule-based skill assessment for DEMO MODE."""
    skills_list = [s.lower() if isinstance(s, str) else s.get('name', '').lower()
                   for s in profile.get('skills', [])]
    goal = profile.get('career_goal', '').lower()

    # Score existing skills
    total_weight = 0
    matched_skills = []
    for skill in skills_list:
        for kb_skill, info in SKILL_KNOWLEDGE_BASE.items():
            if kb_skill in skill or skill in kb_skill:
                total_weight += info['weight']
                matched_skills.append({
                    'skill': skill,
                    'level': 'intermediate' if info['weight'] >= 2 else 'beginner',
                    'note': f'Good foundation in {info["category"]}'
                })
                break

    # Determine overall level
    if total_weight >= 10:
        overall_level = 'advanced'
        readiness = min(85, 60 + total_weight)
    elif total_weight >= 4:
        overall_level = 'intermediate'
        readiness = min(60, 30 + total_weight * 3)
    else:
        overall_level = 'beginner'
        readiness = min(30, total_weight * 5 + 5)

    # Determine skill gaps based on career goal
    gaps = _get_skill_gaps_for_goal(goal, skills_list)

    suggestions = [
        f"Start with {'foundational' if overall_level == 'beginner' else 'advanced'} concepts in your primary focus area.",
        "Build at least 2-3 portfolio projects to demonstrate practical skills.",
        "Practice consistently — even 1 hour daily compounds significantly over time.",
        "Join communities (GitHub, Stack Overflow, Discord) for peer learning.",
        "Take mock interviews and solve coding challenges regularly."
    ]

    return {
        'overall_level': overall_level,
        'level_description': f"You are at the {overall_level} level with {len(matched_skills)} recognized skills.",
        'strengths': matched_skills if matched_skills else [
            {'skill': 'Learning motivation', 'level': 'beginner', 'note': 'Ready to start the journey'}
        ],
        'skill_gaps': gaps,
        'improvement_suggestions': suggestions,
        'estimated_time_to_goal': _estimate_time(overall_level, profile.get('daily_study_hours', 1.0)),
        'readiness_percentage': readiness,
        'ai_mode': 'demo'
    }


def _get_skill_gaps_for_goal(goal: str, existing_skills: list) -> list:
    """Return relevant skill gaps based on career goal."""
    gap_map = {
        'data_science': [
            ('Python', 'high', 'Core language for data science'),
            ('Pandas & NumPy', 'high', 'Essential data manipulation libraries'),
            ('Machine Learning', 'high', 'Core skill for data science roles'),
            ('SQL', 'medium', 'Data querying is fundamental'),
            ('Data Visualization', 'medium', 'Communicate findings effectively'),
            ('Statistics', 'medium', 'Foundation of machine learning'),
        ],
        'web_development': [
            ('HTML & CSS', 'high', 'Foundation of web development'),
            ('JavaScript', 'high', 'Essential for interactive web apps'),
            ('React or Vue.js', 'high', 'Most demanded frontend framework'),
            ('Node.js', 'medium', 'Backend JavaScript development'),
            ('Databases (SQL/NoSQL)', 'medium', 'Data persistence layer'),
            ('REST API design', 'medium', 'Communication between services'),
        ],
        'ai_ml': [
            ('Python', 'high', 'Primary language for AI/ML'),
            ('Mathematics (Linear Algebra, Calculus)', 'high', 'Mathematical foundation for ML'),
            ('Machine Learning Algorithms', 'high', 'Core ML concepts'),
            ('Deep Learning / Neural Networks', 'high', 'Advanced AI techniques'),
            ('PyTorch or TensorFlow', 'medium', 'Leading ML frameworks'),
            ('NLP Basics', 'medium', 'Language understanding for AI'),
        ],
        'cloud_devops': [
            ('Linux', 'high', 'Server administration foundation'),
            ('Docker & Containers', 'high', 'Modern deployment standard'),
            ('Cloud Platform (AWS/GCP/Azure)', 'high', 'Core cloud skills'),
            ('CI/CD Pipelines', 'medium', 'Automation and deployment'),
            ('Infrastructure as Code', 'medium', 'Terraform/Ansible for automation'),
            ('Monitoring & Logging', 'low', 'Operational excellence'),
        ],
        'default': [
            ('Programming Fundamentals', 'high', 'Foundation of all software development'),
            ('Data Structures & Algorithms', 'high', 'Problem-solving skills'),
            ('Version Control (Git)', 'medium', 'Industry-standard collaboration tool'),
            ('Database Basics', 'medium', 'Data management knowledge'),
            ('Problem Solving', 'medium', 'Critical for all tech roles'),
        ]
    }

    if any(k in goal for k in ['data scientist', 'data analyst', 'data science']):
        relevant_gaps = gap_map['data_science']
    elif any(k in goal for k in ['web developer', 'frontend', 'backend', 'full stack']):
        relevant_gaps = gap_map['web_development']
    elif any(k in goal for k in ['ai', 'machine learning', 'ml engineer', 'ai engineer']):
        relevant_gaps = gap_map['ai_ml']
    elif any(k in goal for k in ['cloud', 'devops', 'sre']):
        relevant_gaps = gap_map['cloud_devops']
    else:
        relevant_gaps = gap_map['default']

    # Filter out skills the student already has
    gaps = []
    for skill, priority, reason in relevant_gaps:
        already_has = any(skill.lower() in existing or existing in skill.lower()
                          for existing in existing_skills)
        if not already_has:
            gaps.append({'skill': skill, 'priority': priority, 'reason': reason})

    return gaps[:6]  # Return top 6 gaps


def _estimate_time(level: str, daily_hours: float) -> str:
    base_months = {'beginner': 9, 'intermediate': 6, 'advanced': 3}
    base = base_months.get(level, 9)
    adjusted = base * (1.0 / max(daily_hours, 0.5))
    if adjusted <= 3:
        return "2-3 months"
    elif adjusted <= 6:
        return "3-6 months"
    elif adjusted <= 9:
        return "6-9 months"
    else:
        return "9-12 months"
