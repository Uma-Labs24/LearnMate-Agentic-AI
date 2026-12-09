"""
Roadmap Planning Agent
Generates personalized, phased learning roadmaps based on student profile and skill assessment.
"""

import json
from services.granite_service import call_granite_json, is_connected


def generate_roadmap(profile: dict, assessment: dict) -> dict:
    """
    Generate a full personalized learning roadmap.
    Returns a structured roadmap dict with phases, tasks, projects, and resources.
    """
    if is_connected():
        roadmap = _ai_roadmap(profile, assessment)
        if roadmap and roadmap.get('phases'):
            return roadmap
    return _demo_roadmap(profile, assessment)


def _ai_roadmap(profile: dict, assessment: dict) -> dict:
    """Generate roadmap using IBM Granite AI."""
    skills_list = [s if isinstance(s, str) else s.get('name', '') for s in profile.get('skills', [])]
    gaps = [g.get('skill', '') for g in assessment.get('skill_gaps', [])]
    level = assessment.get('overall_level', 'beginner')
    daily_hours = profile.get('daily_study_hours', 1.0)

    prompt = f"""You are an expert curriculum designer and learning coach. Create a detailed, personalized learning roadmap.

Student Profile:
- Career Goal: {profile.get('career_goal')}
- Current Level: {level}
- Current Skills: {', '.join(skills_list) if skills_list else 'None'}
- Skill Gaps: {', '.join(gaps) if gaps else 'All fundamental skills'}
- Daily Study Hours: {daily_hours}
- Learning Style: {profile.get('learning_style', 'mixed')}
- Education: {profile.get('education_level', 'undergraduate')} in {profile.get('branch', 'Computer Science')}

Create a JSON learning roadmap with 4-6 phases. Each phase should have:
{{
  "title": "Roadmap Title",
  "description": "Overall roadmap description",
  "objective": "What the student will achieve",
  "estimated_duration": "Total duration e.g. 6 months",
  "phases": [
    {{
      "phase_number": 1,
      "emoji": "🚀",
      "heading": "Phase Name",
      "subheading": "What this phase covers",
      "duration": "e.g. 2 weeks",
      "topics": ["Topic 1", "Topic 2", "Topic 3"],
      "subtopics": ["Subtopic 1", "Subtopic 2"],
      "exercises": ["Practice exercise 1", "Practice exercise 2"],
      "projects": ["Mini project: Project Name"],
      "resources": ["Resource 1", "Resource 2"]
    }}
  ]
}}

Make it specific to the career goal. Respond with only valid JSON:"""

    result = call_granite_json(prompt, max_tokens=2000)
    if result['success'] and result.get('data') and isinstance(result['data'], dict):
        roadmap = result['data']
        roadmap['ai_mode'] = result['mode']
        # Ensure phases have required fields
        for i, phase in enumerate(roadmap.get('phases', [])):
            phase.setdefault('phase_number', i + 1)
            phase.setdefault('emoji', ['🚀', '🧩', '🤖', '🏗️', '⚡', '🎓'][i % 6])
            phase.setdefault('topics', [])
            phase.setdefault('exercises', [])
            phase.setdefault('projects', [])
            phase.setdefault('resources', [])
        return roadmap

    return {}


def _demo_roadmap(profile: dict, assessment: dict) -> dict:
    """Generate a comprehensive demo roadmap based on career goal."""
    goal = profile.get('career_goal', '').lower()
    level = assessment.get('overall_level', 'beginner')
    daily_hours = float(profile.get('daily_study_hours', 1.0))

    if any(k in goal for k in ['data scientist', 'data analyst', 'data science']):
        return _data_science_roadmap(profile, level, daily_hours)
    elif any(k in goal for k in ['web developer', 'frontend', 'backend', 'full stack', 'fullstack']):
        return _web_dev_roadmap(profile, level, daily_hours)
    elif any(k in goal for k in ['machine learning', 'ml engineer', 'ai engineer', 'artificial intelligence']):
        return _ai_ml_roadmap(profile, level, daily_hours)
    elif any(k in goal for k in ['cloud', 'devops', 'sre', 'kubernetes']):
        return _cloud_devops_roadmap(profile, level, daily_hours)
    elif any(k in goal for k in ['mobile', 'android', 'ios', 'flutter']):
        return _mobile_roadmap(profile, level, daily_hours)
    else:
        return _general_dev_roadmap(profile, level, daily_hours)


def _calc_duration(daily_hours: float, weeks: int) -> str:
    if daily_hours >= 4:
        actual = max(1, weeks // 2)
    elif daily_hours >= 2:
        actual = weeks
    else:
        actual = weeks * 2
    return f"{actual} week{'s' if actual > 1 else ''}"


def _data_science_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    phases = [
        {
            'phase_number': 1, 'emoji': '🐍',
            'heading': 'Python & Math Foundations',
            'subheading': 'Build a solid programming and mathematical base for data science.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Python syntax and data types', 'Control flow and functions', 'List comprehensions & generators',
                       'Statistics fundamentals', 'Linear algebra basics', 'Probability concepts'],
            'subtopics': ['NumPy arrays and operations', 'Matplotlib for basic plotting'],
            'exercises': ['Solve 20 Python challenges on HackerRank', 'Implement statistical functions from scratch'],
            'projects': ['Mini Project: Student Grade Analyzer with statistics'],
            'resources': ['Python.org official tutorial', 'Khan Academy Statistics', '3Blue1Brown Linear Algebra']
        },
        {
            'phase_number': 2, 'emoji': '🗃️',
            'heading': 'Data Manipulation & Analysis',
            'subheading': 'Master the art of wrangling, cleaning, and exploring data.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Pandas Series and DataFrames', 'Data cleaning and handling missing values',
                       'Exploratory Data Analysis (EDA)', 'SQL for data querying', 'Data merging and reshaping'],
            'subtopics': ['GroupBy operations', 'Pivot tables', 'Time series basics'],
            'exercises': ['Analyze a Kaggle dataset end-to-end', 'Write 15 SQL queries on a sample database'],
            'projects': ['Mini Project: Sales Data Analysis Dashboard', 'Mini Project: COVID-19 Data Exploration'],
            'resources': ['Pandas documentation', 'Mode SQL Tutorial', 'Kaggle Learn Pandas']
        },
        {
            'phase_number': 3, 'emoji': '📊',
            'heading': 'Data Visualization & Storytelling',
            'subheading': 'Transform data into compelling visual stories.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Matplotlib advanced plots', 'Seaborn statistical visualization',
                       'Plotly interactive charts', 'Dashboard design principles', 'Storytelling with data'],
            'subtopics': ['Heatmaps and correlation matrices', 'Geospatial visualization basics'],
            'exercises': ['Recreate 10 professional visualizations', 'Build an interactive chart with Plotly'],
            'projects': ['Mini Project: Business Intelligence Dashboard'],
            'resources': ['Seaborn gallery', 'Storytelling with Data (book)', 'Plotly documentation']
        },
        {
            'phase_number': 4, 'emoji': '🤖',
            'heading': 'Machine Learning Fundamentals',
            'subheading': 'Learn core ML algorithms and model building techniques.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Supervised learning (Regression, Classification)', 'Unsupervised learning (Clustering)',
                       'Model evaluation metrics', 'Scikit-learn workflow', 'Feature engineering',
                       'Cross-validation and overfitting'],
            'subtopics': ['Decision trees and Random Forests', 'SVM and Naive Bayes', 'K-Means and DBSCAN'],
            'exercises': ['Implement linear regression from scratch', 'Compare 5 algorithms on the same dataset'],
            'projects': ['Project: House Price Prediction Model', 'Project: Customer Churn Classification'],
            'resources': ['Scikit-learn documentation', 'Hands-On ML with Scikit-Learn (book)', 'Coursera ML Specialization']
        },
        {
            'phase_number': 5, 'emoji': '🧠',
            'heading': 'Deep Learning & AI',
            'subheading': 'Explore neural networks and advanced AI techniques.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Neural network fundamentals', 'TensorFlow / PyTorch basics', 'CNNs for image data',
                       'RNNs and time series', 'Transfer learning', 'Model deployment basics'],
            'subtopics': ['Keras functional API', 'Hyperparameter tuning', 'GPU training basics'],
            'exercises': ['Build a CNN image classifier', 'Fine-tune a pretrained model'],
            'projects': ['Project: Image Classification App', 'Project: Sentiment Analysis System'],
            'resources': ['fast.ai', 'Deep Learning Specialization (Coursera)', 'PyTorch tutorials']
        },
        {
            'phase_number': 6, 'emoji': '🏆',
            'heading': 'Portfolio & Job Readiness',
            'subheading': 'Build a strong portfolio and prepare for data science roles.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['End-to-end ML project workflow', 'Model deployment with Flask/Streamlit',
                       'GitHub portfolio building', 'Data science interview prep', 'Kaggle competitions'],
            'subtopics': ['Docker basics for ML', 'API development for ML models'],
            'exercises': ['Complete 2 Kaggle competitions', 'Mock technical interviews'],
            'projects': ['Capstone: Full Data Science Project with Deployment'],
            'resources': ['Kaggle', 'GitHub', 'LeetCode', 'Interview Query']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'🎯 Data Science Mastery Roadmap for {name}',
        'description': 'A comprehensive, structured journey from programming foundations to job-ready data scientist.',
        'objective': f'Transform {name} into a skilled data scientist capable of solving real-world problems with data.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }


def _web_dev_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    phases = [
        {
            'phase_number': 1, 'emoji': '🌐',
            'heading': 'Web Fundamentals',
            'subheading': 'Master the building blocks of every website.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['HTML5 structure and semantics', 'CSS3 styling and layout', 'Flexbox and CSS Grid',
                       'Responsive design and media queries', 'CSS animations and transitions'],
            'subtopics': ['Accessibility (ARIA)', 'Cross-browser compatibility'],
            'exercises': ['Build 5 responsive layouts', 'Clone a popular website homepage'],
            'projects': ['Mini Project: Personal Portfolio Website'],
            'resources': ['MDN Web Docs', 'CSS-Tricks', 'freeCodeCamp HTML/CSS']
        },
        {
            'phase_number': 2, 'emoji': '⚡',
            'heading': 'JavaScript Mastery',
            'subheading': 'Make websites interactive and dynamic.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['JavaScript fundamentals', 'DOM manipulation', 'Events and event listeners',
                       'ES6+ features (arrow functions, destructuring, modules)', 'Async JavaScript (Promises, async/await)',
                       'Fetch API and HTTP requests'],
            'subtopics': ['Closures and scope', 'Prototype chain', 'Error handling'],
            'exercises': ['30 JavaScript exercises', 'Build a TODO app with vanilla JS'],
            'projects': ['Mini Project: Weather App using public API', 'Mini Project: Quiz Application'],
            'resources': ['javascript.info', 'Eloquent JavaScript (free book)', 'freeCodeCamp JS']
        },
        {
            'phase_number': 3, 'emoji': '⚛️',
            'heading': 'React.js Frontend Framework',
            'subheading': 'Build modern, component-based user interfaces.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['React components and JSX', 'State and props', 'React Hooks (useState, useEffect)',
                       'React Router for navigation', 'State management (Context API / Redux basics)',
                       'API integration in React'],
            'subtopics': ['Custom hooks', 'Performance optimization', 'React DevTools'],
            'exercises': ['Convert a vanilla JS project to React', 'Build a multi-page React app'],
            'projects': ['Project: E-commerce Product Catalog', 'Project: Blog Application with React'],
            'resources': ['React official docs', 'Scrimba React course', 'Full Stack Open (University of Helsinki)']
        },
        {
            'phase_number': 4, 'emoji': '🔧',
            'heading': 'Backend Development with Node.js',
            'subheading': 'Build powerful server-side applications.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Node.js fundamentals', 'Express.js framework', 'REST API design',
                       'Authentication (JWT, sessions)', 'Database integration (MongoDB/PostgreSQL)',
                       'Error handling and middleware'],
            'subtopics': ['Mongoose ODM', 'bcrypt for password hashing', 'CORS and security headers'],
            'exercises': ['Build a CRUD REST API', 'Implement JWT authentication'],
            'projects': ['Project: Task Management API', 'Project: User Authentication System'],
            'resources': ['Node.js official docs', 'Express.js docs', 'The Odin Project']
        },
        {
            'phase_number': 5, 'emoji': '🗄️',
            'heading': 'Databases & Full Stack Integration',
            'subheading': 'Connect frontend to backend with real databases.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['SQL fundamentals (PostgreSQL)', 'NoSQL with MongoDB', 'Database design and normalization',
                       'ORMs (Sequelize / Prisma)', 'Full stack MERN/PERN integration'],
            'subtopics': ['Database indexing', 'Transactions', 'Data validation'],
            'exercises': ['Design a database schema for an e-commerce app', 'Build full-stack CRUD application'],
            'projects': ['Full Stack Project: Social Media Application'],
            'resources': ['PostgreSQL tutorial', 'MongoDB University', 'Prisma documentation']
        },
        {
            'phase_number': 6, 'emoji': '🚀',
            'heading': 'Deployment & Professional Skills',
            'subheading': 'Ship your applications to the world.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Git and GitHub workflows', 'CI/CD basics', 'Deployment (Vercel, Railway, Heroku)',
                       'Docker basics', 'Performance optimization', 'Web security basics'],
            'subtopics': ['Environment variables', 'SSL/HTTPS', 'Monitoring basics'],
            'exercises': ['Deploy a full stack app', 'Set up a GitHub Actions CI pipeline'],
            'projects': ['Capstone: Full Stack Web Application with Deployment'],
            'resources': ['Vercel docs', 'Docker getting started', 'web.dev performance']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'🌐 Full Stack Web Developer Roadmap for {name}',
        'description': 'A complete path from HTML basics to deploying production-ready full stack web applications.',
        'objective': f'Make {name} a job-ready full stack web developer with modern skills.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }


def _ai_ml_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    phases = [
        {
            'phase_number': 1, 'emoji': '📐',
            'heading': 'Mathematical Foundations for AI',
            'subheading': 'Build the mathematical intuition behind machine learning.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Linear algebra (vectors, matrices, eigenvalues)', 'Calculus (derivatives, gradients, chain rule)',
                       'Probability and statistics', 'Information theory basics', 'Optimization concepts'],
            'subtopics': ['NumPy for mathematics', 'Matplotlib for visualization'],
            'exercises': ['Implement matrix operations in NumPy', 'Visualize gradient descent'],
            'projects': ['Mini Project: Mathematical Concept Visualizer'],
            'resources': ['3Blue1Brown (YouTube)', 'Khan Academy', 'Mathematics for Machine Learning (book)']
        },
        {
            'phase_number': 2, 'emoji': '🐍',
            'heading': 'Python for AI & ML',
            'subheading': 'Master Python tools used in every AI project.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Python advanced features', 'NumPy and Pandas mastery', 'Matplotlib and Seaborn',
                       'Scikit-learn fundamentals', 'Data preprocessing pipelines'],
            'subtopics': ['Jupyter notebooks', 'Virtual environments', 'Code profiling'],
            'exercises': ['Process and visualize a real dataset', 'Build ML pipelines with scikit-learn'],
            'projects': ['Mini Project: Exploratory Data Analysis Report'],
            'resources': ['Kaggle Learn', 'Scikit-learn docs', 'Real Python']
        },
        {
            'phase_number': 3, 'emoji': '🤖',
            'heading': 'Classical Machine Learning',
            'subheading': 'Master traditional ML algorithms in depth.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Linear and Logistic Regression', 'Decision Trees and Random Forests',
                       'SVM, KNN, Naive Bayes', 'Clustering (K-Means, DBSCAN)',
                       'Dimensionality reduction (PCA, t-SNE)', 'Model selection and evaluation'],
            'subtopics': ['Ensemble methods (Gradient Boosting, XGBoost)', 'Feature selection'],
            'exercises': ['Implement 5 algorithms from scratch', 'Kaggle tabular competition'],
            'projects': ['Project: Customer Segmentation System', 'Project: Disease Prediction Model'],
            'resources': ['Hands-On ML (Aurélien Géron)', 'Coursera ML Specialization', 'Papers With Code']
        },
        {
            'phase_number': 4, 'emoji': '🧠',
            'heading': 'Deep Learning',
            'subheading': 'Build and train neural networks for complex tasks.',
            'duration': _calc_duration(daily_hours, 5),
            'topics': ['Neural networks and backpropagation', 'PyTorch fundamentals', 'CNNs for Computer Vision',
                       'RNNs and LSTMs for sequences', 'Attention mechanism basics', 'Transfer learning'],
            'subtopics': ['Batch normalization', 'Dropout regularization', 'Learning rate scheduling'],
            'exercises': ['Build a CNN from scratch', 'Fine-tune ResNet on custom data'],
            'projects': ['Project: Image Classification Web App', 'Project: Time Series Forecasting'],
            'resources': ['fast.ai Practical Deep Learning', 'PyTorch official tutorials', 'Deep Learning Specialization (Coursera)']
        },
        {
            'phase_number': 5, 'emoji': '💬',
            'heading': 'Natural Language Processing & LLMs',
            'subheading': 'Build AI systems that understand and generate human language.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Text preprocessing and tokenization', 'Word embeddings (Word2Vec, GloVe)',
                       'Transformers and self-attention', 'BERT, GPT architectures', 'HuggingFace library',
                       'Prompt engineering basics'],
            'subtopics': ['Retrieval Augmented Generation (RAG)', 'Fine-tuning LLMs'],
            'exercises': ['Build a sentiment analysis classifier', 'Create a chatbot with HuggingFace'],
            'projects': ['Project: Document Q&A System', 'Project: Text Summarization Tool'],
            'resources': ['HuggingFace course', 'Attention Is All You Need (paper)', 'LangChain docs']
        },
        {
            'phase_number': 6, 'emoji': '🏭',
            'heading': 'MLOps & Production AI',
            'subheading': 'Deploy, monitor, and maintain AI systems at scale.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Model deployment (FastAPI, Flask)', 'Docker for ML models',
                       'ML experiment tracking (MLflow)', 'Model monitoring', 'Cloud AI services (IBM watsonx)'],
            'subtopics': ['A/B testing for models', 'Data drift detection'],
            'exercises': ['Deploy a model as a REST API', 'Set up MLflow tracking'],
            'projects': ['Capstone: End-to-End AI System with Deployment'],
            'resources': ['MLflow docs', 'Made With ML', 'Full Stack Deep Learning']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'🤖 AI/ML Engineer Roadmap for {name}',
        'description': 'From mathematical foundations to deploying production AI systems.',
        'objective': f'Make {name} a skilled AI/ML engineer ready for industry roles.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }


def _cloud_devops_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    phases = [
        {
            'phase_number': 1, 'emoji': '🐧',
            'heading': 'Linux & Networking Fundamentals',
            'subheading': 'Master the foundation of all server and cloud work.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Linux command line', 'File systems and permissions', 'Shell scripting (Bash)',
                       'Networking basics (TCP/IP, DNS, HTTP)', 'SSH and remote access'],
            'subtopics': ['Cron jobs', 'Process management', 'Log analysis'],
            'exercises': ['Complete 50 Linux commands exercises', 'Write 5 Bash automation scripts'],
            'projects': ['Mini Project: System Health Monitor Script'],
            'resources': ['Linux Journey', 'The Linux Command Line (book)', 'OverTheWire Bandit']
        },
        {
            'phase_number': 2, 'emoji': '🐳',
            'heading': 'Containers with Docker',
            'subheading': 'Package and ship applications consistently.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Docker concepts and architecture', 'Dockerfiles and images', 'Docker Compose',
                       'Container networking', 'Registry and image management'],
            'subtopics': ['Multi-stage builds', 'Volume management'],
            'exercises': ['Containerize a web application', 'Build multi-container app with Docker Compose'],
            'projects': ['Project: Containerized Microservice Application'],
            'resources': ['Docker official docs', 'Play with Docker', 'KodeKloud Docker']
        },
        {
            'phase_number': 3, 'emoji': '☁️',
            'heading': 'Cloud Platforms (AWS/GCP/Azure)',
            'subheading': 'Deploy and manage cloud infrastructure.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Cloud computing concepts', 'EC2/Compute Engine VMs', 'S3/Cloud Storage',
                       'IAM and security', 'Load balancers', 'Managed databases (RDS)'],
            'subtopics': ['VPC networking', 'Auto-scaling', 'Cost optimization'],
            'exercises': ['Host a static website on S3', 'Deploy a web app on EC2'],
            'projects': ['Project: 3-Tier Application on AWS'],
            'resources': ['AWS Free Tier', 'A Cloud Guru', 'AWS documentation']
        },
        {
            'phase_number': 4, 'emoji': '⚙️',
            'heading': 'CI/CD & Infrastructure as Code',
            'subheading': 'Automate your infrastructure and deployment pipelines.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Git workflows (GitFlow, trunk-based)', 'GitHub Actions', 'Jenkins basics',
                       'Terraform for infrastructure', 'Ansible for configuration management'],
            'subtopics': ['Secrets management', 'Blue-green deployments'],
            'exercises': ['Build a full CI/CD pipeline', 'Write Terraform for a cloud environment'],
            'projects': ['Project: Automated Deployment Pipeline'],
            'resources': ['GitHub Actions docs', 'Terraform tutorials', 'Ansible documentation']
        },
        {
            'phase_number': 5, 'emoji': '🎡',
            'heading': 'Kubernetes & Orchestration',
            'subheading': 'Scale and manage containerized applications.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Kubernetes architecture', 'Pods, Deployments, Services', 'ConfigMaps and Secrets',
                       'Ingress controllers', 'Helm charts', 'Kubernetes monitoring'],
            'subtopics': ['StatefulSets', 'Resource limits and autoscaling'],
            'exercises': ['Deploy an app on minikube', 'Create a Helm chart'],
            'projects': ['Project: Production-Ready K8s Deployment'],
            'resources': ['Kubernetes docs', 'KodeKloud Kubernetes', 'CKAD preparation']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'☁️ Cloud & DevOps Engineer Roadmap for {name}',
        'description': 'From Linux basics to running production systems on Kubernetes.',
        'objective': f'Transform {name} into a skilled Cloud/DevOps engineer.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }


def _mobile_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    phases = [
        {
            'phase_number': 1, 'emoji': '📱',
            'heading': 'Mobile Development Foundations',
            'subheading': 'Understand mobile platforms and UI patterns.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Mobile UX principles', 'Dart language basics', 'Flutter installation and setup',
                       'Widget tree and composition', 'Material Design vs Cupertino'],
            'subtopics': ['Hot reload workflow', 'Layout widgets'],
            'exercises': ['Build 10 Flutter widget examples', 'Implement common UI patterns'],
            'projects': ['Mini Project: Personal Business Card App'],
            'resources': ['Flutter official docs', 'Dart language tour', 'Flutter codelabs']
        },
        {
            'phase_number': 2, 'emoji': '🎨',
            'heading': 'Flutter UI Development',
            'subheading': 'Build beautiful, responsive mobile interfaces.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Navigation and routing', 'State management (setState, Provider)',
                       'Custom widgets', 'Animations', 'Responsive layouts'],
            'subtopics': ['Form validation', 'Gesture detection', 'Custom painters'],
            'exercises': ['Implement complex navigation flows', 'Build animated transitions'],
            'projects': ['Project: E-commerce Mobile App UI'],
            'resources': ['Reso Coder Flutter', 'Flutter Gallery', 'Riverpod docs']
        },
        {
            'phase_number': 3, 'emoji': '🔌',
            'heading': 'Backend Integration & Data',
            'subheading': 'Connect mobile apps to real data sources.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['REST API integration', 'Firebase (Auth, Firestore, Storage)', 'SQLite local database',
                       'Push notifications', 'Maps and location services'],
            'subtopics': ['Offline-first architecture', 'JSON serialization'],
            'exercises': ['Build CRUD app with Firebase', 'Implement real-time updates'],
            'projects': ['Project: Real-time Chat Application'],
            'resources': ['Firebase Flutter docs', 'dio package docs', 'sqflite docs']
        },
        {
            'phase_number': 4, 'emoji': '🏪',
            'heading': 'Publishing & Professional Skills',
            'subheading': 'Ship your app to the app stores.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['App signing and publishing (Google Play)', 'Testing (unit, widget, integration)',
                       'Performance profiling', 'CI/CD for mobile (Fastlane)', 'App store optimization'],
            'subtopics': ['Crash analytics (Firebase Crashlytics)', 'User feedback handling'],
            'exercises': ['Write test suite for a Flutter app', 'Publish a test app'],
            'projects': ['Capstone: Full Mobile App with Publishing'],
            'resources': ['Google Play Console', 'Flutter testing docs', 'Fastlane docs']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'📱 Mobile Developer Roadmap for {name}',
        'description': 'Build cross-platform mobile applications with Flutter from beginner to published.',
        'objective': f'Help {name} build and publish real mobile applications.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }


def _general_dev_roadmap(profile: dict, level: str, daily_hours: float) -> dict:
    name = profile.get('name', 'Student')
    goal = profile.get('career_goal', 'Software Developer')
    phases = [
        {
            'phase_number': 1, 'emoji': '💡',
            'heading': 'Programming Fundamentals',
            'subheading': 'Build strong problem-solving and coding foundations.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['Variables and data types', 'Control flow (if/else, loops)', 'Functions and scope',
                       'Object-Oriented Programming basics', 'Error handling and debugging'],
            'subtopics': ['Recursion basics', 'Code readability and comments'],
            'exercises': ['Solve 30 beginner coding challenges', 'Implement basic algorithms'],
            'projects': ['Mini Project: Student Grade Calculator', 'Mini Project: Simple Calculator'],
            'resources': ['Python.org', 'freeCodeCamp', 'CS50 (Harvard)']
        },
        {
            'phase_number': 2, 'emoji': '🏗️',
            'heading': 'Data Structures & Algorithms',
            'subheading': 'Master the building blocks of efficient software.',
            'duration': _calc_duration(daily_hours, 4),
            'topics': ['Arrays and strings', 'Linked lists', 'Stacks and queues', 'Hash tables',
                       'Trees and graphs', 'Sorting algorithms', 'Searching algorithms'],
            'subtopics': ['Big O notation', 'Space complexity', 'Dynamic programming basics'],
            'exercises': ['Solve 50 LeetCode easy/medium problems', 'Implement each data structure from scratch'],
            'projects': ['Project: Library Management System'],
            'resources': ['LeetCode', 'neetcode.io', 'Grokking Algorithms (book)']
        },
        {
            'phase_number': 3, 'emoji': '🗄️',
            'heading': 'Databases & Backend Basics',
            'subheading': 'Understand data storage and server-side development.',
            'duration': _calc_duration(daily_hours, 3),
            'topics': ['SQL fundamentals', 'Database design and normalization', 'REST API concepts',
                       'HTTP protocol', 'Authentication basics'],
            'subtopics': ['Transactions', 'Indexing', 'Relationships'],
            'exercises': ['Design a database schema', 'Build a basic REST API'],
            'projects': ['Project: Expense Tracker with Database'],
            'resources': ['SQLZoo', 'REST API tutorial', 'Flask documentation']
        },
        {
            'phase_number': 4, 'emoji': '🛠️',
            'heading': 'Tools & Professional Practices',
            'subheading': 'Develop like a professional developer.',
            'duration': _calc_duration(daily_hours, 2),
            'topics': ['Git and GitHub', 'Code review practices', 'Testing basics', 'Documentation',
                       'Agile/Scrum basics', 'Clean code principles'],
            'subtopics': ['Branching strategies', 'CI/CD introduction'],
            'exercises': ['Contribute to an open-source project', 'Write tests for your projects'],
            'projects': ['Capstone: Full Application for Target Role'],
            'resources': ['Pro Git (free book)', 'GitHub documentation', 'Clean Code (book)']
        }
    ]

    total_weeks = sum(int(p['duration'].split()[0]) for p in phases)
    return {
        'title': f'🎯 {goal} Roadmap for {name}',
        'description': f'A structured journey to becoming a {goal}.',
        'objective': f'Give {name} the skills and confidence needed to pursue a career as {goal}.',
        'estimated_duration': f'{total_weeks} weeks (~{round(total_weeks/4)} months)',
        'phases': phases,
        'ai_mode': 'demo'
    }
