"""
LearnMate Flask Application
Main entry point for the LearnMate Agentic AI web application.
"""

import os
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv

from database.db import init_db, get_student, list_students, get_latest_roadmap, \
    get_courses, get_progress_stats, get_chat_history, get_recent_activity, \
    get_latest_assessment, toggle_task, log_activity
from agents.orchestrator import run_onboarding_pipeline, run_task_completion, run_chat
from agents.progress_agent import get_progress_report, get_next_actions
from services.granite_service import is_connected

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'learnmate-fallback-secret-2024')
CORS(app)

# Initialize database on startup
init_db()


# ── Helper ────────────────────────────────────────────────────────────────────

def get_active_student_id():
    """Get the active student_id from session, defaulting to the first student."""
    if 'student_id' in session:
        return session['student_id']
    students = list_students()
    if students:
        sid = students[0]['id']
        session['student_id'] = sid
        return sid
    return None


# ── Page Routes ───────────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Main SPA entry point."""
    return render_template('index.html',
                           ai_connected=is_connected(),
                           ai_mode='live' if is_connected() else 'demo')


# ── API: System Status ────────────────────────────────────────────────────────

@app.route('/api/status')
def api_status():
    """Return system and AI connection status."""
    student_id = get_active_student_id()
    students = list_students()
    return jsonify({
        'ai_connected': is_connected(),
        'ai_mode': 'live' if is_connected() else 'demo',
        'has_students': len(students) > 0,
        'active_student_id': student_id,
        'student_count': len(students)
    })


# ── API: Student Profile ──────────────────────────────────────────────────────

@app.route('/api/student', methods=['GET'])
def api_get_student():
    """Retrieve the active student profile."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found. Please create one first.', 'has_profile': False}), 200

    student = get_student(student_id)
    if not student:
        return jsonify({'error': 'Student not found', 'has_profile': False}), 404

    return jsonify({**student, 'has_profile': True})


@app.route('/api/students', methods=['GET'])
def api_list_students():
    return jsonify(list_students())


@app.route('/api/student/switch/<int:student_id>', methods=['POST'])
def api_switch_student(student_id):
    """Switch the active student in session."""
    student = get_student(student_id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    session['student_id'] = student_id
    return jsonify({'success': True, 'student_id': student_id, 'name': student['name']})


@app.route('/api/onboard', methods=['POST'])
def api_onboard():
    """
    Run the full onboarding pipeline:
    1. Validate & enrich student profile (Student Agent)
    2. Assess skills (Skill Agent)
    3. Generate roadmap (Roadmap Agent)
    4. Recommend courses (Recommendation Agent)
    5. Initialize progress (Progress Agent)
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'errors': ['No data provided']}), 400

    result = run_onboarding_pipeline(data)

    if result.get('success'):
        session['student_id'] = result['student_id']
        return jsonify(result)
    else:
        return jsonify(result), 422


# ── API: Skill Assessment ─────────────────────────────────────────────────────

@app.route('/api/assessment', methods=['GET'])
def api_get_assessment():
    """Retrieve the latest skill assessment for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    assessment = get_latest_assessment(student_id)
    if not assessment:
        return jsonify({'error': 'No assessment found. Complete your profile first.'}), 404

    return jsonify(assessment)


@app.route('/api/assessment/refresh', methods=['POST'])
def api_refresh_assessment():
    """Re-run skill assessment for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    from agents.skill_agent import assess_skills
    from database.db import save_assessment
    student = get_student(student_id)
    assessment = assess_skills(student)
    save_assessment(student_id, assessment)
    log_activity(student_id, 'assessment_refreshed', 'Skill assessment refreshed')
    return jsonify(assessment)


# ── API: Roadmap ──────────────────────────────────────────────────────────────

@app.route('/api/roadmap', methods=['GET'])
def api_get_roadmap():
    """Retrieve the latest learning roadmap for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    roadmap = get_latest_roadmap(student_id)
    if not roadmap:
        return jsonify({'error': 'No roadmap found. Complete your profile first.'}), 404

    return jsonify(roadmap)


@app.route('/api/task/toggle', methods=['POST'])
def api_toggle_task():
    """Mark a roadmap task as complete or incomplete."""
    data = request.get_json(silent=True)
    if not data or 'task_id' not in data:
        return jsonify({'error': 'task_id required'}), 400

    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    task_id = int(data['task_id'])
    completed = bool(data.get('completed', True))

    result = run_task_completion(student_id, task_id, completed)
    return jsonify(result)


# ── API: Course Recommendations ───────────────────────────────────────────────

@app.route('/api/courses', methods=['GET'])
def api_get_courses():
    """Retrieve course recommendations for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    courses = get_courses(student_id)
    if not courses:
        return jsonify({'error': 'No course recommendations yet. Complete your profile first.'}), 404

    return jsonify(courses)


# ── API: Progress ─────────────────────────────────────────────────────────────

@app.route('/api/progress', methods=['GET'])
def api_get_progress():
    """Get comprehensive progress report for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'No student profile found'}), 404

    report = get_progress_report(student_id)
    return jsonify(report)


@app.route('/api/progress/next-actions', methods=['GET'])
def api_next_actions():
    """Get the top next recommended actions."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify([])

    actions = get_next_actions(student_id)
    return jsonify(actions)


# ── API: Dashboard ────────────────────────────────────────────────────────────

@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():
    """Aggregate dashboard data: profile summary, progress, next actions, activity."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'has_profile': False})

    student = get_student(student_id)
    if not student:
        return jsonify({'has_profile': False})

    stats = get_progress_stats(student_id)
    activity = get_recent_activity(student_id, limit=5)
    next_actions = get_next_actions(student_id, count=3)
    assessment = get_latest_assessment(student_id)

    return jsonify({
        'has_profile': True,
        'student': {
            'id': student['id'],
            'name': student['name'],
            'career_goal': student.get('career_goal', ''),
            'education_level': student.get('education_level', ''),
            'branch': student.get('branch', ''),
            'daily_study_hours': student.get('daily_study_hours', 1.0)
        },
        'progress': stats,
        'next_actions': next_actions,
        'recent_activity': activity,
        'overall_level': assessment.get('overall_level', 'beginner') if assessment else 'beginner',
        'ai_mode': 'live' if is_connected() else 'demo'
    })


# ── API: AI Chat ──────────────────────────────────────────────────────────────

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Send a message to the AI Learning Coach."""
    data = request.get_json(silent=True)
    if not data or not data.get('message', '').strip():
        return jsonify({'error': 'Message is required'}), 400

    student_id = get_active_student_id()
    if not student_id:
        return jsonify({'error': 'Please complete your profile first to chat with the coach.'}), 404

    result = run_chat(student_id, data['message'].strip())
    return jsonify(result)


@app.route('/api/chat/history', methods=['GET'])
def api_chat_history():
    """Get chat history for the active student."""
    student_id = get_active_student_id()
    if not student_id:
        return jsonify([])

    history = get_chat_history(student_id, limit=50)
    return jsonify(history)


# ── Error Handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': f'Internal server error: {str(e)}'}), 500


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    debug = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 'yes')
    port = int(os.getenv('PORT', 5000))
    print(f"\n{'='*55}")
    print(f"  🚀 LearnMate Agentic AI — Starting Server")
    print(f"{'='*55}")
    print(f"  🌐 URL:        http://localhost:{port}")
    print(f"  🤖 IBM Granite: {'✅ Connected (LIVE)' if is_connected() else '⚠️  DEMO MODE (no credentials)'}")
    print(f"  🗄️  Database:   learnmate.db (SQLite)")
    print(f"{'='*55}\n")
    app.run(debug=debug, host='0.0.0.0', port=port)
