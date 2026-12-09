"""
Student Understanding Agent
Collects, structures, and validates student profile information.
"""

from services.granite_service import call_granite, is_connected


EDUCATION_LEVELS = ['high_school', 'undergraduate', 'graduate', 'postgraduate', 'professional', 'self_learner']
LEARNING_STYLES = ['visual', 'reading', 'hands_on', 'video', 'mixed']


def validate_profile(profile: dict) -> dict:
    """Validate and normalize a student profile dict. Returns {'valid': bool, 'errors': list, 'profile': dict}."""
    errors = []
    cleaned = {}

    name = str(profile.get('name', '')).strip()
    if not name or len(name) < 2:
        errors.append('Name must be at least 2 characters.')
    cleaned['name'] = name

    email = str(profile.get('email', '')).strip().lower()
    if not email or '@' not in email:
        errors.append('A valid email address is required.')
    cleaned['email'] = email

    edu = str(profile.get('education_level', '')).strip().lower()
    cleaned['education_level'] = edu if edu in EDUCATION_LEVELS else 'undergraduate'

    cleaned['branch'] = str(profile.get('branch', '')).strip()
    cleaned['career_goal'] = str(profile.get('career_goal', '')).strip()
    if not cleaned['career_goal']:
        errors.append('Career goal is required.')

    style = str(profile.get('learning_style', 'mixed')).strip().lower()
    cleaned['learning_style'] = style if style in LEARNING_STYLES else 'mixed'

    try:
        hours = float(profile.get('daily_study_hours', 1.0))
        cleaned['daily_study_hours'] = max(0.5, min(hours, 12.0))
    except (ValueError, TypeError):
        cleaned['daily_study_hours'] = 1.0

    raw_skills = profile.get('skills', [])
    if isinstance(raw_skills, str):
        raw_skills = [s.strip() for s in raw_skills.split(',') if s.strip()]
    cleaned['skills'] = raw_skills[:20]  # Cap at 20

    raw_interests = profile.get('interests', [])
    if isinstance(raw_interests, str):
        raw_interests = [i.strip() for i in raw_interests.split(',') if i.strip()]
    cleaned['interests'] = raw_interests[:10]

    return {'valid': len(errors) == 0, 'errors': errors, 'profile': cleaned}


def enrich_profile_with_ai(profile: dict) -> dict:
    """
    Use IBM Granite to analyze the student profile and suggest learning categories.
    Falls back gracefully if AI is unavailable.
    """
    if not is_connected():
        return _demo_enrich(profile)

    prompt = f"""You are an expert educational advisor. Analyze this student profile and provide structured insights.

Student Profile:
- Name: {profile.get('name')}
- Education Level: {profile.get('education_level')}
- Branch/Department: {profile.get('branch')}
- Career Goal: {profile.get('career_goal')}
- Current Skills: {', '.join([s if isinstance(s, str) else s.get('name', '') for s in profile.get('skills', [])])}
- Interests: {', '.join(profile.get('interests', []))}
- Daily Study Hours: {profile.get('daily_study_hours', 1.0)}
- Learning Style: {profile.get('learning_style', 'mixed')}

Provide a JSON response with:
{{
  "learning_category": "one of: beginner_developer, intermediate_developer, data_science, ai_ml, web_development, mobile_development, cloud_devops, cybersecurity, general_it",
  "experience_summary": "1-2 sentence summary of their current level",
  "readiness_score": integer 1-10,
  "primary_focus_area": "main area they should focus on",
  "secondary_focus_areas": ["list", "of", "2-3", "secondary", "areas"]
}}

Respond with only valid JSON:"""

    from services.granite_service import call_granite_json
    result = call_granite_json(prompt, max_tokens=400)
    if result['success'] and result.get('data'):
        profile['ai_insights'] = result['data']
        profile['ai_mode'] = result['mode']
    else:
        profile.update(_demo_enrich(profile))

    return profile


def _demo_enrich(profile: dict) -> dict:
    """Generate demo insights based on career goal keywords."""
    goal = profile.get('career_goal', '').lower()
    skills = [s if isinstance(s, str) else s.get('name', '') for s in profile.get('skills', [])]
    skill_count = len(skills)

    if any(k in goal for k in ['data scientist', 'data analyst', 'machine learning', 'ai', 'ml']):
        category = 'data_science'
        focus = 'Data Science & Machine Learning'
    elif any(k in goal for k in ['web developer', 'frontend', 'backend', 'full stack', 'fullstack']):
        category = 'web_development'
        focus = 'Web Development'
    elif any(k in goal for k in ['cloud', 'devops', 'kubernetes', 'docker']):
        category = 'cloud_devops'
        focus = 'Cloud & DevOps'
    elif any(k in goal for k in ['mobile', 'android', 'ios', 'flutter', 'react native']):
        category = 'mobile_development'
        focus = 'Mobile Development'
    elif any(k in goal for k in ['cyber', 'security', 'ethical hacker']):
        category = 'cybersecurity'
        focus = 'Cybersecurity'
    else:
        category = 'beginner_developer'
        focus = 'Software Development'

    readiness = min(10, max(1, skill_count * 2 + 1))
    profile['ai_insights'] = {
        'learning_category': category,
        'experience_summary': f"Student has {skill_count} known skills and aims to become a {profile.get('career_goal', 'developer')}.",
        'readiness_score': readiness,
        'primary_focus_area': focus,
        'secondary_focus_areas': ['Problem Solving', 'Projects', 'Soft Skills']
    }
    profile['ai_mode'] = 'demo'
    return profile
