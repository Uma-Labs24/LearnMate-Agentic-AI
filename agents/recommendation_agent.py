"""
Course Recommendation Agent
Recommends relevant courses and learning resources tailored to student goals and skill gaps.
"""

import json
from services.granite_service import call_granite_json, is_connected


def recommend_courses(profile: dict, assessment: dict) -> list:
    """
    Generate personalized course recommendations.
    Returns a list of course dicts.
    """
    if is_connected():
        courses = _ai_recommendations(profile, assessment)
        if courses:
            return courses
    return _demo_recommendations(profile, assessment)


def _ai_recommendations(profile: dict, assessment: dict) -> list:
    """AI-powered course recommendations using IBM Granite."""
    skills_list = [s if isinstance(s, str) else s.get('name', '') for s in profile.get('skills', [])]
    gaps = [g.get('skill', '') for g in assessment.get('skill_gaps', [])]

    prompt = f"""You are an expert educational advisor. Recommend 6 specific courses for this student.

Student Profile:
- Career Goal: {profile.get('career_goal')}
- Current Level: {assessment.get('overall_level', 'beginner')}
- Current Skills: {', '.join(skills_list) if skills_list else 'None'}
- Skill Gaps: {', '.join(gaps[:4]) if gaps else 'Foundational skills'}
- Daily Study Hours: {profile.get('daily_study_hours', 1.0)}
- Learning Style: {profile.get('learning_style', 'mixed')}

Return a JSON array of exactly 6 course recommendations:
[
  {{
    "title": "Course title",
    "description": "2-sentence description of what it covers",
    "difficulty": "beginner|intermediate|advanced",
    "duration": "e.g. 4 weeks",
    "skills_covered": ["skill1", "skill2", "skill3"],
    "reason": "Why this course is perfect for this student",
    "resource_url": "URL if known, or empty string",
    "platform": "e.g. Coursera, Udemy, YouTube, edX"
  }}
]

Prioritize courses that directly address skill gaps. Respond with only valid JSON array:"""

    result = call_granite_json(prompt, max_tokens=1500)
    if result['success'] and result.get('data') and isinstance(result['data'], list):
        courses = result['data']
        for c in courses:
            c['ai_mode'] = result['mode']
        return courses[:6]
    return []


def _demo_recommendations(profile: dict, assessment: dict) -> list:
    """Rule-based course recommendations for DEMO MODE."""
    goal = profile.get('career_goal', '').lower()
    level = assessment.get('overall_level', 'beginner')
    gaps = [g.get('skill', '').lower() for g in assessment.get('skill_gaps', [])]

    all_courses = _get_course_library()

    # Filter relevant courses based on goal
    if any(k in goal for k in ['data scientist', 'data analyst', 'data science']):
        relevant_keys = ['python_ds', 'pandas', 'ml_coursera', 'statistics', 'sql', 'visualization']
    elif any(k in goal for k in ['web developer', 'frontend', 'backend', 'full stack', 'fullstack']):
        relevant_keys = ['html_css', 'javascript', 'react', 'nodejs', 'mongodb', 'git']
    elif any(k in goal for k in ['machine learning', 'ai engineer', 'ml engineer', 'artificial intelligence']):
        relevant_keys = ['python_ds', 'ml_coursera', 'deep_learning', 'pytorch', 'nlp', 'mlops']
    elif any(k in goal for k in ['cloud', 'devops']):
        relevant_keys = ['linux', 'docker', 'aws', 'kubernetes', 'terraform', 'ci_cd']
    elif any(k in goal for k in ['mobile', 'android', 'flutter']):
        relevant_keys = ['flutter', 'dart', 'firebase', 'mobile_ui', 'android', 'git']
    else:
        relevant_keys = ['python_ds', 'git', 'sql', 'algorithms', 'javascript', 'linux']

    # Level adjustment: add intermediate/advanced if not beginner
    if level in ('intermediate', 'advanced'):
        relevant_keys = relevant_keys[2:] + relevant_keys[:2]

    courses = []
    for key in relevant_keys[:6]:
        if key in all_courses:
            course = all_courses[key].copy()
            course['ai_mode'] = 'demo'
            # Customize reason
            gap_match = any(skill in course.get('title', '').lower() or
                            skill in ' '.join(course.get('skills_covered', [])).lower()
                            for skill in gaps[:3])
            if gap_match:
                course['reason'] = f"Directly addresses your identified skill gap. {course['reason']}"
            courses.append(course)

    return courses


def _get_course_library() -> dict:
    return {
        'python_ds': {
            'title': 'Python for Everybody Specialization',
            'description': 'Learn Python programming from the ground up. Covers data structures, web data, and databases.',
            'difficulty': 'beginner', 'duration': '8 weeks',
            'skills_covered': ['Python', 'Programming Basics', 'Data Structures'],
            'reason': 'The most popular Python course for beginners with over 2M learners.',
            'resource_url': 'https://www.coursera.org/specializations/python',
            'platform': 'Coursera'
        },
        'pandas': {
            'title': 'Pandas & Data Analysis with Python',
            'description': 'Master data manipulation with Pandas. Covers DataFrames, cleaning, EDA, and visualization.',
            'difficulty': 'intermediate', 'duration': '4 weeks',
            'skills_covered': ['Pandas', 'NumPy', 'Data Analysis', 'EDA'],
            'reason': 'Pandas is the #1 tool used by data scientists daily.',
            'resource_url': 'https://www.kaggle.com/learn/pandas',
            'platform': 'Kaggle Learn'
        },
        'ml_coursera': {
            'title': 'Machine Learning Specialization',
            'description': 'Andrew Ng\'s updated ML course. Covers supervised, unsupervised, and reinforcement learning.',
            'difficulty': 'intermediate', 'duration': '12 weeks',
            'skills_covered': ['Machine Learning', 'Neural Networks', 'TensorFlow', 'Model Evaluation'],
            'reason': 'The gold standard ML course trusted by millions worldwide.',
            'resource_url': 'https://www.coursera.org/specializations/machine-learning-introduction',
            'platform': 'Coursera'
        },
        'statistics': {
            'title': 'Statistics for Data Science',
            'description': 'Learn probability, hypothesis testing, and statistical inference for data-driven decisions.',
            'difficulty': 'beginner', 'duration': '6 weeks',
            'skills_covered': ['Statistics', 'Probability', 'Hypothesis Testing', 'Distributions'],
            'reason': 'Statistics is the mathematical foundation of all data science work.',
            'resource_url': 'https://www.khanacademy.org/math/statistics-probability',
            'platform': 'Khan Academy'
        },
        'sql': {
            'title': 'Complete SQL for Data Analysis',
            'description': 'SQL from basics to advanced. Covers SELECT, JOINs, subqueries, window functions, and performance.',
            'difficulty': 'beginner', 'duration': '4 weeks',
            'skills_covered': ['SQL', 'Database Queries', 'Data Analysis', 'Window Functions'],
            'reason': 'SQL is used in 90% of data-related jobs and is non-negotiable.',
            'resource_url': 'https://mode.com/sql-tutorial/',
            'platform': 'Mode Analytics'
        },
        'visualization': {
            'title': 'Data Visualization with Python',
            'description': 'Create compelling charts and dashboards using Matplotlib, Seaborn, and Plotly.',
            'difficulty': 'intermediate', 'duration': '3 weeks',
            'skills_covered': ['Matplotlib', 'Seaborn', 'Plotly', 'Storytelling with Data'],
            'reason': 'Communicating insights visually is one of the highest-valued data science skills.',
            'resource_url': 'https://www.kaggle.com/learn/data-visualization',
            'platform': 'Kaggle Learn'
        },
        'html_css': {
            'title': 'Responsive Web Design Certification',
            'description': 'Build responsive websites with HTML5 and CSS3. Covers Flexbox, Grid, and media queries.',
            'difficulty': 'beginner', 'duration': '6 weeks',
            'skills_covered': ['HTML5', 'CSS3', 'Flexbox', 'CSS Grid', 'Responsive Design'],
            'reason': 'The definitive free HTML/CSS certification for web development beginners.',
            'resource_url': 'https://www.freecodecamp.org/learn/2022/responsive-web-design/',
            'platform': 'freeCodeCamp'
        },
        'javascript': {
            'title': 'JavaScript Algorithms and Data Structures',
            'description': 'Complete JavaScript course covering ES6+, OOP, functional programming, and algorithms.',
            'difficulty': 'beginner', 'duration': '8 weeks',
            'skills_covered': ['JavaScript', 'ES6+', 'DOM', 'Algorithms', 'OOP'],
            'reason': 'JavaScript is the language of the web — mastering it opens every door.',
            'resource_url': 'https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/',
            'platform': 'freeCodeCamp'
        },
        'react': {
            'title': 'React - The Complete Guide',
            'description': 'Build modern React apps with hooks, context, Redux, and Next.js.',
            'difficulty': 'intermediate', 'duration': '10 weeks',
            'skills_covered': ['React', 'Hooks', 'Redux', 'Next.js', 'Component Architecture'],
            'reason': 'React powers 40%+ of the web. It\'s the most in-demand frontend framework.',
            'resource_url': 'https://www.udemy.com/course/react-the-complete-guide-incl-redux/',
            'platform': 'Udemy'
        },
        'nodejs': {
            'title': 'Node.js, Express, MongoDB Bootcamp',
            'description': 'Build RESTful APIs and full stack apps with Node.js, Express, and MongoDB.',
            'difficulty': 'intermediate', 'duration': '8 weeks',
            'skills_covered': ['Node.js', 'Express.js', 'MongoDB', 'REST APIs', 'Authentication'],
            'reason': 'Node.js is the most popular backend for JavaScript developers.',
            'resource_url': 'https://www.udemy.com/course/nodejs-express-mongodb-bootcamp/',
            'platform': 'Udemy'
        },
        'mongodb': {
            'title': 'MongoDB University - Developer Path',
            'description': 'Official MongoDB certification path covering CRUD, aggregation, and schema design.',
            'difficulty': 'intermediate', 'duration': '6 weeks',
            'skills_covered': ['MongoDB', 'Aggregation Pipeline', 'Schema Design', 'Atlas'],
            'reason': 'Official certification from MongoDB — highly credible for employers.',
            'resource_url': 'https://learn.mongodb.com/',
            'platform': 'MongoDB University'
        },
        'git': {
            'title': 'Git & GitHub - Complete Version Control',
            'description': 'Master Git from commits to branches, PRs, and collaborative workflows.',
            'difficulty': 'beginner', 'duration': '2 weeks',
            'skills_covered': ['Git', 'GitHub', 'Version Control', 'Branching', 'Collaboration'],
            'reason': 'Git is used by 100% of professional developers — it\'s a must-have skill.',
            'resource_url': 'https://learngitbranching.js.org/',
            'platform': 'Learn Git Branching'
        },
        'deep_learning': {
            'title': 'Deep Learning Specialization',
            'description': 'Andrew Ng\'s 5-course deep learning series covering CNNs, RNNs, and optimization.',
            'difficulty': 'advanced', 'duration': '16 weeks',
            'skills_covered': ['Deep Learning', 'Neural Networks', 'CNNs', 'RNNs', 'TensorFlow'],
            'reason': 'The most comprehensive and respected deep learning course available.',
            'resource_url': 'https://www.coursera.org/specializations/deep-learning',
            'platform': 'Coursera'
        },
        'pytorch': {
            'title': 'PyTorch for Deep Learning Bootcamp',
            'description': 'Hands-on PyTorch course covering tensors, autograd, CNNs, and model deployment.',
            'difficulty': 'intermediate', 'duration': '8 weeks',
            'skills_covered': ['PyTorch', 'Neural Networks', 'GPU Training', 'Model Deployment'],
            'reason': 'PyTorch is the leading framework in research and fast-growing in production.',
            'resource_url': 'https://www.udemy.com/course/pytorch-for-deep-learning/',
            'platform': 'Udemy'
        },
        'nlp': {
            'title': 'Natural Language Processing Specialization',
            'description': 'Complete NLP course covering text processing, transformers, and building NLP systems.',
            'difficulty': 'advanced', 'duration': '16 weeks',
            'skills_covered': ['NLP', 'Transformers', 'BERT', 'Word Embeddings', 'HuggingFace'],
            'reason': 'NLP and LLMs are the hottest AI specialization in 2024-2025.',
            'resource_url': 'https://www.coursera.org/specializations/natural-language-processing',
            'platform': 'Coursera'
        },
        'mlops': {
            'title': 'MLOps Specialization',
            'description': 'Learn to deploy, monitor, and maintain ML models in production environments.',
            'difficulty': 'advanced', 'duration': '12 weeks',
            'skills_covered': ['MLflow', 'Docker', 'CI/CD for ML', 'Model Monitoring', 'Feature Stores'],
            'reason': 'MLOps skills are increasingly required as companies deploy more AI systems.',
            'resource_url': 'https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops',
            'platform': 'Coursera'
        },
        'linux': {
            'title': 'Linux Foundation System Administration',
            'description': 'Complete Linux administration covering commands, scripting, networking, and security.',
            'difficulty': 'beginner', 'duration': '6 weeks',
            'skills_covered': ['Linux', 'Bash Scripting', 'System Administration', 'Networking'],
            'reason': 'Linux is the operating system of the cloud — mandatory for DevOps/Cloud engineers.',
            'resource_url': 'https://linuxjourney.com/',
            'platform': 'Linux Journey'
        },
        'docker': {
            'title': 'Docker & Kubernetes Complete Course',
            'description': 'Master containerization with Docker and orchestration with Kubernetes.',
            'difficulty': 'intermediate', 'duration': '8 weeks',
            'skills_covered': ['Docker', 'Kubernetes', 'Containers', 'DevOps', 'Microservices'],
            'reason': 'Docker+Kubernetes is the standard deployment stack in modern cloud environments.',
            'resource_url': 'https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/',
            'platform': 'Udemy'
        },
        'aws': {
            'title': 'AWS Certified Solutions Architect Associate',
            'description': 'Prepare for the AWS SAA-C03 certification covering core AWS services and architecture.',
            'difficulty': 'intermediate', 'duration': '10 weeks',
            'skills_covered': ['AWS', 'EC2', 'S3', 'RDS', 'VPC', 'IAM', 'Cloud Architecture'],
            'reason': 'AWS is the market leader in cloud — this cert is one of the most valuable in IT.',
            'resource_url': 'https://aws.amazon.com/training/',
            'platform': 'AWS Training'
        },
        'kubernetes': {
            'title': 'Certified Kubernetes Administrator (CKA) Prep',
            'description': 'Hands-on Kubernetes training for the CKA certification exam.',
            'difficulty': 'advanced', 'duration': '8 weeks',
            'skills_covered': ['Kubernetes', 'K8s Administration', 'Networking', 'Security', 'Troubleshooting'],
            'reason': 'Kubernetes skills command premium salaries in the cloud industry.',
            'resource_url': 'https://www.cncf.io/certification/cka/',
            'platform': 'CNCF / KodeKloud'
        },
        'terraform': {
            'title': 'HashiCorp Terraform Associate Certification',
            'description': 'Learn Infrastructure as Code with Terraform for multi-cloud environments.',
            'difficulty': 'intermediate', 'duration': '5 weeks',
            'skills_covered': ['Terraform', 'Infrastructure as Code', 'AWS/GCP/Azure', 'DevOps'],
            'reason': 'Terraform is the industry standard for infrastructure automation.',
            'resource_url': 'https://developer.hashicorp.com/terraform/tutorials',
            'platform': 'HashiCorp Developer'
        },
        'ci_cd': {
            'title': 'CI/CD with GitHub Actions and Jenkins',
            'description': 'Build automated testing and deployment pipelines from scratch.',
            'difficulty': 'intermediate', 'duration': '4 weeks',
            'skills_covered': ['GitHub Actions', 'Jenkins', 'CI/CD', 'Automation', 'DevOps'],
            'reason': 'Every modern development team uses CI/CD pipelines.',
            'resource_url': 'https://docs.github.com/en/actions',
            'platform': 'GitHub'
        },
        'flutter': {
            'title': 'Flutter & Dart - The Complete Guide',
            'description': 'Build beautiful iOS and Android apps with Flutter from scratch.',
            'difficulty': 'beginner', 'duration': '10 weeks',
            'skills_covered': ['Flutter', 'Dart', 'Mobile UI', 'State Management', 'Firebase'],
            'reason': 'Flutter lets you build for iOS, Android, web, and desktop from one codebase.',
            'resource_url': 'https://www.udemy.com/course/learn-flutter-dart-to-build-ios-android-apps/',
            'platform': 'Udemy'
        },
        'dart': {
            'title': 'Dart Programming Language Complete Course',
            'description': 'Master Dart syntax, OOP, async/await, and type system before learning Flutter.',
            'difficulty': 'beginner', 'duration': '3 weeks',
            'skills_covered': ['Dart', 'OOP', 'Async Programming', 'Type System'],
            'reason': 'Learning Dart well makes Flutter development much smoother.',
            'resource_url': 'https://dart.dev/guides',
            'platform': 'Dart.dev'
        },
        'firebase': {
            'title': 'Firebase for Flutter Developers',
            'description': 'Integrate Firebase Auth, Firestore, Cloud Storage, and Push Notifications in Flutter.',
            'difficulty': 'intermediate', 'duration': '4 weeks',
            'skills_covered': ['Firebase', 'Authentication', 'Firestore', 'Cloud Storage', 'Real-time'],
            'reason': 'Firebase is the go-to backend for mobile apps — no server required.',
            'resource_url': 'https://firebase.google.com/docs/flutter/setup',
            'platform': 'Google Firebase'
        },
        'mobile_ui': {
            'title': 'Mobile UX Design Fundamentals',
            'description': 'Learn mobile design principles, Figma for app design, and UX best practices.',
            'difficulty': 'beginner', 'duration': '3 weeks',
            'skills_covered': ['UX Design', 'Figma', 'Mobile Design Patterns', 'Prototyping'],
            'reason': 'Good mobile UX knowledge makes you a more complete mobile developer.',
            'resource_url': 'https://www.figma.com/resources/learn-design/',
            'platform': 'Figma'
        },
        'android': {
            'title': 'Android App Development with Kotlin',
            'description': 'Build native Android apps with Kotlin, Jetpack Compose, and Android architecture patterns.',
            'difficulty': 'intermediate', 'duration': '8 weeks',
            'skills_covered': ['Kotlin', 'Android', 'Jetpack Compose', 'MVVM', 'Room Database'],
            'reason': 'Native Android development remains in high demand for performance-critical apps.',
            'resource_url': 'https://developer.android.com/courses',
            'platform': 'Android Developers'
        },
        'algorithms': {
            'title': 'Data Structures & Algorithms Bootcamp',
            'description': 'Complete DSA course covering arrays, trees, graphs, dynamic programming, and coding interviews.',
            'difficulty': 'intermediate', 'duration': '8 weeks',
            'skills_covered': ['Data Structures', 'Algorithms', 'Problem Solving', 'Coding Interviews', 'Big O Notation'],
            'reason': 'DSA is tested in every technical interview — this skill is essential for any developer.',
            'resource_url': 'https://neetcode.io/roadmap',
            'platform': 'NeetCode'
        }
    }
