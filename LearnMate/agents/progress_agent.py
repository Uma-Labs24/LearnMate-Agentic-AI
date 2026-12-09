"""
Progress Monitoring Agent
Tracks completed topics, calculates progress, identifies pending items and learning gaps.
"""

from datetime import datetime, timedelta
from database import db


def get_progress_report(student_id: int) -> dict:
    """
    Generate a comprehensive progress report for a student.
    Returns a full progress dict with percentages, streaks, and next actions.
    """
    stats = db.get_progress_stats(student_id)
    roadmap = db.get_latest_roadmap(student_id)
    activity = db.get_recent_activity(student_id, limit=20)

    if not roadmap:
        return {
            'has_roadmap': False,
            'message': 'No learning roadmap generated yet. Create your profile to get started!',
            'total': 0, 'completed': 0, 'percentage': 0
        }

    tasks = roadmap.get('tasks', [])
    phases = roadmap.get('phases', [])

    # Phase-level progress
    phase_progress = {}
    for task in tasks:
        pidx = task['phase_index']
        if pidx not in phase_progress:
            phase_name = phases[pidx]['heading'] if pidx < len(phases) else f'Phase {pidx + 1}'
            phase_emoji = phases[pidx].get('emoji', '📚') if pidx < len(phases) else '📚'
            phase_progress[pidx] = {
                'name': phase_name, 'emoji': phase_emoji,
                'total': 0, 'completed': 0, 'percentage': 0
            }
        phase_progress[pidx]['total'] += 1
        if task['is_completed']:
            phase_progress[pidx]['completed'] += 1

    for pp in phase_progress.values():
        pp['percentage'] = round(pp['completed'] / pp['total'] * 100 if pp['total'] > 0 else 0, 1)

    # Completed vs pending breakdown
    completed_tasks = [t for t in tasks if t['is_completed']]
    pending_tasks = [t for t in tasks if not t['is_completed']]

    # Topic types breakdown
    type_stats = {}
    for task in tasks:
        t_type = task.get('task_type', 'topic')
        if t_type not in type_stats:
            type_stats[t_type] = {'total': 0, 'completed': 0}
        type_stats[t_type]['total'] += 1
        if task['is_completed']:
            type_stats[t_type]['completed'] += 1

    # Learning streak calculation
    streak = _calculate_streak(activity)

    # Weekly progress
    weekly = _get_weekly_progress(activity)

    # Next recommended task
    next_task = None
    for task in pending_tasks:
        if task.get('task_type') == 'topic':
            next_task = task
            break
    if not next_task and pending_tasks:
        next_task = pending_tasks[0]

    # Skills improved (approximate from completed phases)
    skills_improved = []
    for pidx, pp in phase_progress.items():
        if pp['percentage'] >= 50 and pidx < len(phases):
            phase = phases[pidx]
            skills_improved.extend(phase.get('topics', [])[:2])

    return {
        'has_roadmap': True,
        'roadmap_title': roadmap.get('title', 'Learning Roadmap'),
        'total': stats['total'],
        'completed': stats['completed'],
        'percentage': stats['percentage'],
        'phase_progress': list(phase_progress.values()),
        'completed_tasks': completed_tasks[-5:],  # Last 5 completed
        'pending_count': len(pending_tasks),
        'type_stats': type_stats,
        'streak_days': streak,
        'weekly_progress': weekly,
        'next_task': next_task,
        'skills_improved': skills_improved[:5],
        'recent_activity': activity[:5]
    }


def _calculate_streak(activity: list) -> int:
    """Calculate the current learning streak in days."""
    if not activity:
        return 0

    dates = set()
    for item in activity:
        try:
            dt = datetime.fromisoformat(item['created_at'][:10])
            dates.add(dt.date())
        except Exception:
            pass

    if not dates:
        return 0

    today = datetime.utcnow().date()
    streak = 0
    current_date = today

    while current_date in dates:
        streak += 1
        current_date -= timedelta(days=1)

    # Check yesterday if today has no activity
    if streak == 0:
        yesterday = today - timedelta(days=1)
        current_date = yesterday
        while current_date in dates:
            streak += 1
            current_date -= timedelta(days=1)

    return streak


def _get_weekly_progress(activity: list) -> list:
    """Get the last 7 days of task completion counts."""
    week = {}
    today = datetime.utcnow().date()
    for i in range(7):
        day = today - timedelta(days=i)
        week[day.isoformat()] = 0

    for item in activity:
        if item.get('activity_type') == 'task_completed':
            try:
                date_str = item['created_at'][:10]
                if date_str in week:
                    week[date_str] += 1
            except Exception:
                pass

    # Return as list ordered oldest to newest
    return [{'date': k, 'count': v} for k, v in sorted(week.items())]


def get_next_actions(student_id: int, count: int = 3) -> list:
    """Return the top next learning actions for the student."""
    report = get_progress_report(student_id)
    if not report.get('has_roadmap'):
        return [{'action': 'Complete your profile to generate a personalized roadmap', 'type': 'setup'}]

    roadmap = db.get_latest_roadmap(student_id)
    if not roadmap:
        return []

    tasks = roadmap.get('tasks', [])
    pending = [t for t in tasks if not t['is_completed']]

    actions = []
    for task in pending[:count]:
        type_map = {
            'topic': '📖 Study',
            'exercise': '💪 Practice',
            'project': '🏗️ Build'
        }
        prefix = type_map.get(task.get('task_type', 'topic'), '📖 Study')
        actions.append({
            'action': f"{prefix}: {task['task_text']}",
            'task_id': task['id'],
            'type': task.get('task_type', 'topic')
        })

    return actions
