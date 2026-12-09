"""
Adaptive Learning Coach Agent
Analyzes progress, adapts recommendations, answers questions, and guides the student's next steps.
"""

from services.granite_service import call_granite, is_connected
from database import db


def get_coaching_response(student_id: int, user_message: str) -> dict:
    """
    Generate a coaching response to a student's question or message.
    Uses student profile and roadmap as context.
    Returns {'response': str, 'ai_mode': str, 'suggestions': list}
    """
    student = db.get_student(student_id)
    roadmap = db.get_latest_roadmap(student_id)
    history = db.get_chat_history(student_id, limit=6)
    stats = db.get_progress_stats(student_id)

    if is_connected():
        return _ai_coaching(student, roadmap, stats, history, user_message)
    return _demo_coaching(student, roadmap, stats, user_message)


def _ai_coaching(student: dict, roadmap: dict, stats: dict, history: list, user_message: str) -> dict:
    """AI-powered coaching using IBM Granite."""
    name = student.get('name', 'Student')
    goal = student.get('career_goal', 'Software Developer')
    level_pct = stats.get('percentage', 0)

    # Build conversation history
    history_text = ''
    for msg in history[-4:]:
        role = 'Student' if msg['role'] == 'user' else 'Coach'
        history_text += f"{role}: {msg['content']}\n"

    # Roadmap context
    roadmap_context = ''
    if roadmap:
        phases = roadmap.get('phases', [])[:3]
        for p in phases:
            roadmap_context += f"- {p.get('emoji', '')} {p.get('heading', '')}: {', '.join(p.get('topics', [])[:3])}\n"

    prompt = f"""You are LearnMate, a knowledgeable, encouraging, and practical AI learning coach. 
You are helping {name}, who wants to become a {goal}.

Student Context:
- Current Progress: {level_pct}% of roadmap completed
- Education: {student.get('education_level', 'undergraduate')} in {student.get('branch', 'Computer Science')}
- Learning Style: {student.get('learning_style', 'mixed')}
- Daily Study Time: {student.get('daily_study_hours', 1.0)} hours

Learning Roadmap Overview:
{roadmap_context if roadmap_context else 'No roadmap generated yet.'}

Recent Conversation:
{history_text}

Student: {user_message}

Instructions:
- Be warm, encouraging, and specific
- Give actionable advice
- Reference their career goal and progress
- Keep responses concise (3-5 paragraphs max)
- Use emojis sparingly but meaningfully
- If they ask about a concept, explain it clearly with examples

Coach LearnMate:"""

    result = call_granite(prompt, max_tokens=600, temperature=0.7)

    if result['success']:
        response = result['text']
        # Clean up the response if it starts with "Coach LearnMate:" or similar
        for prefix in ['Coach LearnMate:', 'LearnMate:', 'AI Coach:', 'Coach:']:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()

        suggestions = _extract_suggestions(user_message, student)
        return {'response': response, 'ai_mode': result['mode'], 'suggestions': suggestions}

    # Fallback to demo if AI call failed
    demo = _demo_coaching(student, None, stats, user_message)
    demo['ai_mode'] = 'demo'
    return demo


def _demo_coaching(student: dict, roadmap: dict, stats: dict, user_message: str) -> dict:
    """Rule-based coaching for DEMO MODE."""
    msg = user_message.lower().strip()
    name = student.get('name', 'Student')
    goal = student.get('career_goal', 'Developer')
    pct = stats.get('percentage', 0)

    response = ''

    # Greeting detection
    if any(w in msg for w in ['hi', 'hello', 'hey', 'good morning', 'good evening']):
        _momentum = "Amazing progress! Keep up the momentum! 🚀" if pct > 50 else "Every step forward counts — let's keep building! 💪"
        response = (
            f"👋 Hello {name}! Great to see you back on LearnMate!\n\n"
            f"You're currently at **{pct}%** of your learning roadmap toward becoming a **{goal}**. "
            f"{_momentum}\n\n"
            f"What would you like to work on today? I can help you understand concepts, suggest what to study next, or answer any questions you have."
        )

    # Progress/next step questions
    elif any(w in msg for w in ['what should i learn', 'next', 'what to study', 'where do i start', 'help me']):
        completed = stats.get('completed', 0)
        total = stats.get('total', 0)
        if roadmap:
            tasks = roadmap.get('tasks', [])
            pending = [t for t in tasks if not t['is_completed']]
            if pending:
                next_t = pending[0]
                _prog_msg = "You're making excellent progress!" if pct > 30 else "You're building a strong foundation!"
                response = (
                    f"🗺️ Based on your roadmap, here's what I recommend you tackle next, {name}:\n\n"
                    f"**📖 {next_t['task_text']}**\n\n"
                    f"You've completed **{completed}/{total}** tasks ({pct}%). "
                    f"{_prog_msg}\n\n"
                    f"💡 **Tip:** Break this topic into 25-minute focused sessions (Pomodoro technique). "
                    f"With {student.get('daily_study_hours', 1.0)} hours/day, you can make meaningful progress every day."
                )
            else:
                response = f"🎉 Incredible, {name}! You've completed all your roadmap tasks! Time to work on portfolio projects and apply for roles as a **{goal}**!"
        else:
            response = (
                f"Hey {name}! To get personalized study recommendations, complete your profile and generate your learning roadmap first. "
                f"Once that's done, I'll be able to guide you step by step toward becoming a **{goal}**!"
            )

    # Motivation / struggling
    elif any(w in msg for w in ['struggling', 'difficult', 'hard', 'confused', 'lost', 'stuck', 'overwhelmed']):
        response = (
            f"💙 I hear you, {name}. Learning to code or mastering a new field genuinely is challenging — and that's completely normal!\n\n"
            f"Here's what I suggest:\n\n"
            f"1. **Break it down** — take the confusing concept and find one simpler example first.\n"
            f"2. **Active recall** — instead of re-reading, try explaining the concept out loud as if teaching someone else.\n"
            f"3. **Build something small** — even a 20-line program using the concept solidifies understanding.\n"
            f"4. **Take a break** — a 10-minute walk genuinely helps the brain consolidate information.\n\n"
            f"You chose to pursue this path for a reason. As a future **{goal}**, every challenge you overcome makes you stronger. 💪"
        )

    # Concept explanation
    elif any(w in msg for w in ['explain', 'what is', 'how does', 'what are', 'difference between', 'define']):
        response = (
            f"🧠 Great question, {name}! I'd love to explain that concept for you.\n\n"
            f"While I'm in demo mode and can't use IBM Granite's full knowledge right now, here's a general tip:\n\n"
            f"**To understand any technical concept effectively:**\n"
            f"1. 🔍 Search for the official documentation first\n"
            f"2. 📺 Watch a 5-10 minute YouTube explanation\n"
            f"3. ✍️ Write a 3-line summary in your own words\n"
            f"4. 🛠️ Build a minimal example (even 10 lines of code)\n\n"
            f"For your journey toward **{goal}**, resources like **MDN, Python Docs, or the official framework documentation** are your best friends.\n\n"
            f"💡 Once IBM Granite is connected, I'll provide detailed, personalized explanations directly!"
        )

    # Career/job advice
    elif any(w in msg for w in ['job', 'career', 'interview', 'salary', 'resume', 'portfolio', 'hire']):
        _apply_msg = "you're in a great position to start applying!" if pct > 60 else "keep building — you're getting there!"
        response = (
            f"💼 Career advice — great timing, {name}!\n\n"
            f"As an aspiring **{goal}**, here's what actually helps you get hired:\n\n"
            f"1. **Portfolio projects** — 3-5 real projects on GitHub matter more than certifications\n"
            f"2. **Solve LeetCode problems** — even 50-100 easy/medium problems builds interview confidence\n"
            f"3. **Network actively** — LinkedIn, local meetups, hackathons, open-source contributions\n"
            f"4. **Document your learning** — a blog, YouTube channel, or public notes show depth\n"
            f"5. **Apply early and often** — apply before you feel 100% ready. That feeling never comes.\n\n"
            f"At {pct}% through your roadmap, {_apply_msg}"
        )

    # Time / schedule
    elif any(w in msg for w in ['time', 'schedule', 'study plan', 'daily', 'routine', 'hours']):
        hours = student.get('daily_study_hours', 1.0)
        response = (
            f"⏰ Time management is crucial, {name}! With {hours} hours per day, here's a suggested study rhythm:\n\n"
            f"**Recommended Daily Schedule:**\n"
            f"- 🔄 **Warm-up (10 min):** Review yesterday's notes or last concept\n"
            f"- 📖 **Deep Study (60% of time):** New concepts from your roadmap\n"
            f"- 💪 **Practice (30% of time):** Exercises or coding challenges\n"
            f"- 🛠️ **Build (10% of time):** Even 15 minutes on a project adds up\n\n"
            f"**Key principles:**\n"
            f"- Consistency beats intensity — {hours}h every day > 7h once a week\n"
            f"- Use the Pomodoro technique (25 min focus, 5 min break)\n"
            f"- Track what you complete — it builds motivation\n\n"
            f"At this pace, you'll reach your goal as a **{goal}** in {_estimate_completion(pct, hours)}!"
        )

    # Default fallback
    else:
        response = (
            f"🤖 Thanks for your message, {name}!\n\n"
            f"I'm your LearnMate AI coach, here to help you on your journey to becoming a **{goal}**. "
            f"You're currently at **{pct}%** of your roadmap.\n\n"
            f"I can help you with:\n"
            f"- 📖 Explaining concepts in your roadmap\n"
            f"- 🗺️ Suggesting what to learn next\n"
            f"- 💪 Motivation and study strategies\n"
            f"- 💼 Career guidance and interview prep\n"
            f"- ⏰ Study schedule and time management\n\n"
            f"What would you like to explore today? Feel free to ask anything! 😊"
        )

    suggestions = _extract_suggestions(user_message, student)
    return {'response': response, 'ai_mode': 'demo', 'suggestions': suggestions}


def _extract_suggestions(user_message: str, student: dict) -> list:
    """Generate follow-up question suggestions based on context."""
    goal = student.get('career_goal', 'Developer')
    base_suggestions = [
        f"What should I learn next for {goal}?",
        "How can I improve my learning speed?",
        "What projects should I build for my portfolio?",
        "How do I prepare for technical interviews?",
        "Can you suggest a daily study schedule?"
    ]
    return base_suggestions[:3]


def _estimate_completion(current_pct: float, daily_hours: float) -> str:
    remaining = 100 - current_pct
    months = max(1, round((remaining / 100) * (8 / max(daily_hours, 0.5))))
    return f"approximately {months} month{'s' if months > 1 else ''}"


def analyze_and_adapt(student_id: int) -> dict:
    """
    Analyze student progress and generate adaptive recommendations.
    Called when student progress is updated or goals change.
    """
    student = db.get_student(student_id)
    stats = db.get_progress_stats(student_id)
    activity = db.get_recent_activity(student_id, limit=10)

    pct = stats.get('percentage', 0)
    recent_completions = sum(1 for a in activity if a.get('activity_type') == 'task_completed')

    # Determine learning velocity
    if recent_completions >= 5:
        velocity = 'fast'
        message = f"🚀 Excellent momentum, {student.get('name', 'Student')}! You've been very active lately."
    elif recent_completions >= 2:
        velocity = 'steady'
        message = f"📈 Good steady progress, {student.get('name', 'Student')}! Keep the consistency going."
    else:
        velocity = 'slow'
        message = f"💙 Hey {student.get('name', 'Student')}, let's get back on track! Small daily actions add up."

    adaptations = []
    if velocity == 'fast':
        adaptations.append('Consider tackling the next phase ahead of schedule')
        adaptations.append('Start your first portfolio project to consolidate skills')
    elif velocity == 'steady':
        adaptations.append('Maintain your current pace — consistency is key')
        adaptations.append('Review completed topics to reinforce learning')
    else:
        adaptations.append('Try committing to just 20 minutes daily to rebuild momentum')
        adaptations.append('Focus on one small task at a time — celebrate each completion')

    return {
        'velocity': velocity,
        'message': message,
        'adaptations': adaptations,
        'progress_percentage': pct
    }
