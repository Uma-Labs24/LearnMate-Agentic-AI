# 🎓 LearnMate — Agentic AI for Personalized Course Pathways

> An intelligent AI learning coach powered by IBM Granite (IBM watsonx.ai) that understands your goals, assesses your skills, generates a personalized learning roadmap, recommends courses, tracks progress, and adapts in real time.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🏠 **Dashboard** | Welcome, progress summary, next actions, recent activity |
| 👤 **Student Profile** | Detailed profile with skills, goals, learning preferences |
| 🧠 **AI Skill Assessment** | Strengths, skill gaps, proficiency level, improvement suggestions |
| 🗺️ **Personalized Roadmap** | Phased learning plans with topics, exercises, mini-projects |
| 📚 **Course Recommendations** | 6 AI-curated courses with reasons, difficulty, duration |
| 📈 **Progress Tracking** | Phase-by-phase progress, streak, weekly activity chart |
| 💬 **AI Learning Coach** | Real-time chat with context-aware AI coaching |

---

## 🤖 Agentic AI Architecture

Six specialized agents orchestrated through `agents/orchestrator.py`:

```
1. Student Understanding Agent  → validate_profile() + enrich_profile_with_ai()
2. Skill Assessment Agent       → assess_skills() → strengths + gaps + level
3. Roadmap Planning Agent       → generate_roadmap() → phased learning plan
4. Course Recommendation Agent  → recommend_courses() → 6 curated courses
5. Progress Monitoring Agent    → get_progress_report() → stats + streak
6. Adaptive Learning Coach      → get_coaching_response() → real-time coaching
```

Each agent runs sequentially during onboarding and independently on demand.

---

## 🏗️ Project Structure

```
LearnMate-Agentic-AI/
│
├── app.py                      # Flask application with all API routes
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
├── verify_setup.py             # Import verification script
│
├── agents/
│   ├── student_agent.py        # Profile validation & enrichment
│   ├── skill_agent.py          # Skill assessment & gap analysis
│   ├── roadmap_agent.py        # Roadmap generation (6 career paths)
│   ├── recommendation_agent.py # Course recommendation (30+ courses)
│   ├── progress_agent.py       # Progress tracking & streak calculation
│   ├── coach_agent.py          # AI chat coach & adaptive learning
│   └── orchestrator.py         # Multi-agent workflow coordinator
│
├── services/
│   └── granite_service.py      # IBM Granite / watsonx.ai API client
│
├── database/
│   └── db.py                   # SQLite database (all CRUD operations)
│
├── templates/
│   └── index.html              # Single Page Application (SPA) template
│
└── static/
    ├── css/style.css           # Premium IBM-inspired design system
    └── js/script.js            # Full SPA JavaScript (fetch API, DOM)
```

---

## 🚀 Installation & Setup

### Step 1 — Clone or navigate to the repository
```cmd
cd "c:\Users\SIRI LAPTOPS\Documents\LearnMate\LearnMate-Agentic-AI"
```

### Step 2 — Create and activate a virtual environment (recommended)
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3 — Install dependencies
```cmd
pip install -r requirements.txt
```

### Step 4 — Configure environment variables
Copy the example file and edit it:
```cmd
copy .env.example .env
```
Edit `.env` and optionally add your IBM credentials (see IBM Granite section below).

### Step 5 — Verify setup
```cmd
python verify_setup.py
```

### Step 6 — Run the application
```cmd
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🤖 IBM Granite Integration

LearnMate uses IBM Granite (`ibm/granite-13b-instruct-v2`) via the IBM watsonx.ai REST API.

### To enable LIVE mode:

1. Create a free account at [IBM Cloud](https://cloud.ibm.com)
2. Create an [IBM watsonx.ai project](https://dataplatform.cloud.ibm.com)
3. Generate an [API key](https://cloud.ibm.com/iam/apikeys)
4. Add to your `.env` file:

```env
IBM_WATSONX_API_KEY=your_actual_api_key_here
IBM_WATSONX_PROJECT_ID=your_project_id_here
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### Without credentials — DEMO MODE:

The application runs fully in **DEMO MODE** with no credentials required:
- All 6 agents work with built-in rule-based logic
- 6 unique career-specific roadmaps (Data Science, Web Dev, AI/ML, Cloud/DevOps, Mobile, General Dev)
- 30+ real course recommendations from Coursera, Udemy, freeCodeCamp, etc.
- Full chat coaching with contextual responses
- Complete progress tracking and task management

> **DEMO MODE is clearly labelled** throughout the UI — the app never claims IBM Granite is connected unless a real API call succeeds.

---

## 🧪 Testing Different Profiles

Test these different student profiles to verify unique roadmaps are generated:

| Profile | Career Goal | Expected Roadmap |
|---------|------------|------------------|
| Alice Chen | Data Scientist | Python → Pandas → ML → Deep Learning |
| Bob Kumar | Full Stack Web Developer | HTML/CSS → JS → React → Node.js |
| Carol Lee | ML Engineer | Math → Python → Classical ML → Deep Learning → NLP |
| David Patel | Cloud DevOps Engineer | Linux → Docker → AWS → Kubernetes |
| Emma Singh | Mobile Developer | Dart → Flutter → Firebase → Publishing |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main SPA |
| GET | `/api/status` | AI connection status |
| POST | `/api/onboard` | Full 5-agent onboarding pipeline |
| GET | `/api/student` | Active student profile |
| GET | `/api/assessment` | Latest skill assessment |
| POST | `/api/assessment/refresh` | Re-run skill assessment |
| GET | `/api/roadmap` | Active learning roadmap |
| POST | `/api/task/toggle` | Mark task complete/incomplete |
| GET | `/api/courses` | Course recommendations |
| GET | `/api/progress` | Progress report |
| POST | `/api/chat` | AI coach chat |
| GET | `/api/chat/history` | Chat history |
| GET | `/api/dashboard` | Aggregated dashboard data |

---

## 🎨 Design System

- **Background:** White + Light Blue (`#f4f7fb`)
- **Primary:** IBM Blue (`#0f62fe`)
- **Text:** Navy (`#161616`)
- **Accents:** Soft Yellow (`#f1c21b`), Green (`#24a148`)
- **Font:** Inter (system-ui fallback)
- **Responsive:** Desktop, Tablet, Mobile

---

## 📋 Requirements

- Python 3.8+
- pip
- Modern web browser

---

*Built with ❤️ using Flask, SQLite, IBM Granite (watsonx.ai), and vanilla JS.*
