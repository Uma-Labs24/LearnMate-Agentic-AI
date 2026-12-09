"""
LearnMate Import Verification Script
Run this to check that all modules load correctly before starting the app.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

errors = []

def test(name, fn):
    try:
        fn()
        print(f"  ✅ {name}")
    except Exception as e:
        errors.append(f"{name}: {e}")
        print(f"  ❌ {name}: {e}")

print("\n🔍 LearnMate — Import Verification\n" + "="*45)

test("Flask", lambda: __import__('flask'))
test("Flask-CORS", lambda: __import__('flask_cors'))
test("python-dotenv", lambda: __import__('dotenv'))
test("requests", lambda: __import__('requests'))
test("SQLite3 (stdlib)", lambda: __import__('sqlite3'))
test("database.db", lambda: __import__('database.db'))
test("services.granite_service", lambda: __import__('services.granite_service'))
test("agents.student_agent", lambda: __import__('agents.student_agent'))
test("agents.skill_agent", lambda: __import__('agents.skill_agent'))
test("agents.roadmap_agent", lambda: __import__('agents.roadmap_agent'))
test("agents.recommendation_agent", lambda: __import__('agents.recommendation_agent'))
test("agents.progress_agent", lambda: __import__('agents.progress_agent'))
test("agents.coach_agent", lambda: __import__('agents.coach_agent'))
test("agents.orchestrator", lambda: __import__('agents.orchestrator'))
test("app module loads", lambda: __import__('app'))

print("\n" + "="*45)
if errors:
    print(f"❌ {len(errors)} error(s) found. Fix before running.\n")
    sys.exit(1)
else:
    print(f"✅ All imports successful! Run with: python app.py\n")
