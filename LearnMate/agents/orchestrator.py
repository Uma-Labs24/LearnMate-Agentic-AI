"""
LearnMate Orchestrator
Coordinates the multi-agent workflow for the full LearnMate pipeline.

Agent Execution Order:
1. Student Understanding Agent  → validate & enrich profile
2. Skill Assessment Agent       → assess skills and gaps
3. Roadmap Planning Agent       → generate learning roadmap
4. Course Recommendation Agent  → recommend courses
5. Progress Monitoring Agent    → (runs on demand / post task update)
6. Adaptive Learning Coach      → (runs on demand / chat)
"""

from agents import student_agent, skill_agent, roadmap_agent, recommendation_agent, progress_agent, coach_agent
from database import db
from services.granite_service import is_connected


def run_onboarding_pipeline(profile_data: dict) -> dict:
    """
    Execute the full onboarding pipeline for a new or updated student profile.
    Returns a comprehensive result dict with all agent outputs.
    """
    results = {
        'ai_mode': 'live' if is_connected() else 'demo',
        'pipeline_steps': [],
        'errors': []
    }

    # ── Step 1: Student Understanding Agent ──────────────────────────────────
    _log_step(results, 'student_agent', 'Validating and enriching student profile...')
    validation = student_agent.validate_profile(profile_data)
    if not validation['valid']:
        results['errors'] = validation['errors']
        results['success'] = False
        return results

    cleaned_profile = validation['profile']

    # Enrich profile with AI insights
    enriched_profile = student_agent.enrich_profile_with_ai(cleaned_profile)
    _log_step(results, 'student_agent', 'Profile validated and enriched ✓', enriched_profile.get('ai_insights'))

    # Save student to database
    student_id = db.save_student(enriched_profile)
    results['student_id'] = student_id
    db.log_activity(student_id, 'profile_updated', f"Profile updated for goal: {cleaned_profile.get('career_goal')}")

    # ── Step 2: Skill Assessment Agent ───────────────────────────────────────
    _log_step(results, 'skill_agent', 'Assessing skills and identifying gaps...')
    assessment = skill_agent.assess_skills(enriched_profile)
    assessment_id = db.save_assessment(student_id, assessment)
    results['assessment'] = assessment
    _log_step(results, 'skill_agent', f"Assessment complete: {assessment.get('overall_level')} level ✓",
              {'level': assessment.get('overall_level'), 'gaps': len(assessment.get('skill_gaps', []))})
    db.log_activity(student_id, 'assessment_completed',
                    f"Skill assessment: {assessment.get('overall_level')} level, {len(assessment.get('skill_gaps', []))} gaps identified")

    # ── Step 3: Roadmap Planning Agent ───────────────────────────────────────
    _log_step(results, 'roadmap_agent', 'Generating personalized learning roadmap...')
    roadmap = roadmap_agent.generate_roadmap(enriched_profile, assessment)
    roadmap_id = db.save_roadmap(student_id, roadmap)
    results['roadmap'] = roadmap
    results['roadmap_id'] = roadmap_id
    phase_count = len(roadmap.get('phases', []))
    _log_step(results, 'roadmap_agent', f"Roadmap created with {phase_count} phases ✓",
              {'phases': phase_count, 'title': roadmap.get('title')})
    db.log_activity(student_id, 'roadmap_generated',
                    f"Roadmap '{roadmap.get('title', '')}' created with {phase_count} phases")

    # ── Step 4: Course Recommendation Agent ──────────────────────────────────
    _log_step(results, 'recommendation_agent', 'Generating course recommendations...')
    courses = recommendation_agent.recommend_courses(enriched_profile, assessment)
    db.save_courses(student_id, courses)
    results['courses'] = courses
    _log_step(results, 'recommendation_agent', f"{len(courses)} courses recommended ✓",
              {'count': len(courses)})
    db.log_activity(student_id, 'courses_recommended',
                    f"{len(courses)} courses recommended for {cleaned_profile.get('career_goal')}")

    # ── Step 5: Initial Progress Report ──────────────────────────────────────
    _log_step(results, 'progress_agent', 'Generating initial progress report...')
    progress = progress_agent.get_progress_report(student_id)
    results['progress'] = progress
    _log_step(results, 'progress_agent', 'Progress baseline established ✓')

    results['success'] = True
    results['profile'] = enriched_profile
    return results


def run_task_completion(student_id: int, task_id: int, completed: bool) -> dict:
    """
    Handle task completion/uncompletion and trigger adaptive analysis.
    """
    db.toggle_task(task_id, completed)

    if completed:
        # Get task details for activity log
        roadmap = db.get_latest_roadmap(student_id)
        if roadmap:
            task = next((t for t in roadmap.get('tasks', []) if t['id'] == task_id), None)
            if task:
                db.log_activity(student_id, 'task_completed',
                                f"Completed: {task['task_text']} ({task.get('task_type', 'topic')})")

    # Progress update
    stats = db.get_progress_stats(student_id)

    # Adaptive analysis
    adaptation = coach_agent.analyze_and_adapt(student_id)

    return {
        'success': True,
        'progress': stats,
        'adaptation': adaptation
    }


def run_chat(student_id: int, user_message: str) -> dict:
    """
    Process a chat message through the Adaptive Learning Coach Agent.
    Saves conversation history and returns the coaching response.
    """
    # Save user message
    db.save_chat_message(student_id, 'user', user_message)

    # Get coaching response
    response = coach_agent.get_coaching_response(student_id, user_message)

    # Save assistant response
    db.save_chat_message(student_id, 'assistant', response['response'])

    return response


def _log_step(results: dict, agent: str, message: str, data: dict = None):
    """Add a pipeline step log entry."""
    step = {'agent': agent, 'message': message}
    if data:
        step['data'] = data
    results['pipeline_steps'].append(step)
