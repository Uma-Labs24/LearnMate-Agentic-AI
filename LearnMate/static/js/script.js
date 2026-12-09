/**
 * LearnMate – Agentic AI for Personalized Course Pathways
 * Main JavaScript — full SPA interactivity
 */

'use strict';

// ── State ─────────────────────────────────────────────────────────────────────
const State = {
  currentPage: 'dashboard',
  studentId: null,
  hasProfile: false,
  aiMode: 'demo',
  roadmapData: null,
  progressData: null,
};

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  checkStatus();
  navigate('dashboard');
  setupSkillTagPreview();
  setupHoursSlider();
  loadChatHistory();
});

async function checkStatus() {
  try {
    const data = await api('/api/status');
    State.aiMode = data.ai_mode;
    State.studentId = data.active_student_id;
    State.hasProfile = data.has_students;
    updateAIBadge(data.ai_mode);
  } catch (e) {
    updateAIBadge('demo');
  }
}

// ── Navigation ────────────────────────────────────────────────────────────────
function navigate(page) {
  // Update active nav item
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.page === page);
  });

  // Hide all pages, show target
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  const target = document.getElementById(`page-${page}`);
  if (target) target.classList.add('active');

  State.currentPage = page;

  // Load page-specific data
  switch (page) {
    case 'dashboard': loadDashboard(); break;
    case 'assessment': loadAssessment(); break;
    case 'roadmap': loadRoadmap(); break;
    case 'courses': loadCourses(); break;
    case 'progress': loadProgress(); break;
    case 'coach': setupCoach(); break;
    case 'profile': loadProfileForm(); break;
  }

  // Close mobile sidebar
  document.getElementById('sidebar').classList.remove('mobile-open');
  document.getElementById('sidebar-overlay').classList.remove('show');
}

// ── Mobile Sidebar ─────────────────────────────────────────────────────────────
function toggleMobileSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  sidebar.classList.toggle('mobile-open');
  overlay.classList.toggle('show');
}

// ── AI Mode Badge ──────────────────────────────────────────────────────────────
function updateAIBadge(mode) {
  const badge = document.getElementById('ai-status-badge');
  const text = document.getElementById('ai-status-text');
  const mobileDot = document.getElementById('mobile-ai-dot');

  if (mode === 'live') {
    badge.className = 'ai-badge live';
    text.textContent = 'IBM Granite Live';
    if (mobileDot) { mobileDot.className = 'mobile-ai-dot live'; }
  } else {
    badge.className = 'ai-badge demo';
    text.textContent = 'Demo Mode';
    if (mobileDot) { mobileDot.className = 'mobile-ai-dot demo'; }
  }
}

function renderAIBadge(mode, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (mode === 'live') {
    el.innerHTML = '<span class="badge badge-green">🤖 IBM Granite Live</span>';
  } else {
    el.innerHTML = '<span class="badge badge-yellow">⚡ Demo Mode</span>';
  }
}

// ── API Helper ────────────────────────────────────────────────────────────────
async function api(url, options = {}) {
  const defaults = { headers: { 'Content-Type': 'application/json' } };
  const res = await fetch(url, { ...defaults, ...options });
  const data = await res.json();
  if (!res.ok) throw { status: res.status, data };
  return data;
}

async function apiPost(url, body) {
  return api(url, {
    method: 'POST',
    body: JSON.stringify(body)
  });
}

// ── Dashboard ─────────────────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const data = await api('/api/dashboard');

    if (!data.has_profile) {
      document.getElementById('dashboard-no-profile').style.display = 'block';
      document.getElementById('dashboard-content').style.display = 'none';
      return;
    }

    document.getElementById('dashboard-no-profile').style.display = 'none';
    document.getElementById('dashboard-content').style.display = 'block';

    const { student, progress, next_actions, recent_activity, overall_level, ai_mode } = data;

    // Update welcome
    document.getElementById('dash-welcome').textContent =
      `Welcome back, ${student.name}! 🎯 Goal: ${student.career_goal}`;

    // Stats cards
    document.getElementById('dash-progress-pct').textContent = `${progress.percentage}%`;
    document.getElementById('dash-completed').textContent = progress.completed;
    document.getElementById('dash-level').textContent = capitalise(overall_level);
    renderAIBadge(ai_mode, 'dash-ai-badge');

    // Load streak from progress report
    loadProgressStats();

    // Student summary
    renderStudentSummary(student, 'dash-student-summary');

    // Next actions
    renderNextActions(next_actions, 'dash-next-actions');

    // Progress detail (phase progress bars)
    renderDashProgress(progress, 'dash-progress-detail');

    // Recent activity
    renderActivity(recent_activity, 'dash-activity');

  } catch (e) {
    console.error('Dashboard load error:', e);
    document.getElementById('dashboard-no-profile').style.display = 'block';
    document.getElementById('dashboard-content').style.display = 'none';
  }
}

async function loadProgressStats() {
  try {
    const prog = await api('/api/progress');
    document.getElementById('dash-streak').textContent = prog.streak_days || 0;

    // Update progress %
    document.getElementById('dash-progress-pct').textContent = `${prog.percentage || 0}%`;
    document.getElementById('dash-completed').textContent = prog.completed || 0;
  } catch (e) { /* silent */ }
}

function renderStudentSummary(student, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  const rows = [
    { label: 'Education', value: formatEducation(student.education_level) },
    { label: 'Branch', value: student.branch || '—' },
    { label: 'Career Goal', value: student.career_goal },
    { label: 'Daily Study', value: `${student.daily_study_hours}h/day` },
  ];
  el.innerHTML = rows.map(r => `
    <div class="student-summary-row">
      <div class="summary-label">${r.label}</div>
      <div class="summary-value">${r.value}</div>
    </div>
  `).join('');
}

function renderNextActions(actions, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (!actions || actions.length === 0) {
    el.innerHTML = '<p class="text-muted">Complete your profile to see recommendations.</p>';
    return;
  }
  el.innerHTML = actions.map(a => `
    <div class="next-action-item" onclick="navigate('roadmap')">
      <span>→</span>
      <span>${esc(a.action)}</span>
    </div>
  `).join('');
}

function renderDashProgress(progress, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  const pct = progress.percentage || 0;
  el.innerHTML = `
    <div class="progress-bar-wrapper">
      <div class="progress-label" style="display:flex;justify-content:space-between;font-size:12px;color:var(--navy-50);font-weight:600;margin-bottom:8px">
        <span>Overall Completion</span>
        <span>${pct}%</span>
      </div>
      <div class="progress-bar-track">
        <div class="progress-bar-fill" id="dash-prog-fill" style="width:0%"></div>
      </div>
    </div>
    <div style="margin-top:12px;font-size:13px;color:var(--navy-50)">
      ${progress.completed || 0} of ${progress.total || 0} tasks completed
    </div>
  `;
  setTimeout(() => {
    const fill = document.getElementById('dash-prog-fill');
    if (fill) fill.style.width = `${pct}%`;
  }, 50);
}

function renderActivity(activity, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (!activity || activity.length === 0) {
    el.innerHTML = '<p class="text-muted">No recent activity yet. Start your roadmap!</p>';
    return;
  }
  el.innerHTML = activity.map(a => `
    <div class="activity-item">
      <div class="activity-dot"></div>
      <div class="activity-text">${esc(a.description)}</div>
      <div class="activity-time">${timeAgo(a.created_at)}</div>
    </div>
  `).join('');
}

// ── Profile Form ──────────────────────────────────────────────────────────────
async function loadProfileForm() {
  try {
    const student = await api('/api/student');
    if (!student.has_profile) return;

    // Fill in form fields
    setField('f-name', student.name);
    setField('f-email', student.email);
    setField('f-edu', student.education_level);
    setField('f-branch', student.branch);
    setField('f-goal', student.career_goal);
    setField('f-style', student.learning_style);

    if (student.daily_study_hours) {
      const slider = document.getElementById('f-hours');
      if (slider) {
        slider.value = student.daily_study_hours;
        updateHoursLabel(student.daily_study_hours);
      }
    }

    if (student.skills && student.skills.length > 0) {
      const skillNames = student.skills.map(s => s.name || s).join(', ');
      setField('f-skills', skillNames);
      updateSkillTags(skillNames);
    }

    if (student.interests && student.interests.length > 0) {
      setField('f-interests', student.interests.join(', '));
    }
  } catch (e) { /* new student — form starts empty */ }
}

function setField(id, value) {
  const el = document.getElementById(id);
  if (el && value !== undefined && value !== null) el.value = value;
}

function setupSkillTagPreview() {
  const skillInput = document.getElementById('f-skills');
  if (skillInput) {
    skillInput.addEventListener('input', () => updateSkillTags(skillInput.value));
  }
}

function updateSkillTags(raw) {
  const container = document.getElementById('skill-tags-preview');
  if (!container) return;
  const skills = raw.split(',').map(s => s.trim()).filter(s => s.length > 1);
  container.innerHTML = skills.map(s =>
    `<span class="skill-tag">${esc(s)}</span>`
  ).join('');
}

function setupHoursSlider() {
  const val = document.querySelector('#f-hours');
  if (val) updateHoursLabel(val.value);
}

function updateHoursLabel(val) {
  const label = document.getElementById('hours-label');
  if (label) label.textContent = `${val} hour${parseFloat(val) !== 1 ? 's' : ''}/day`;
}

async function submitProfile(e) {
  e.preventDefault();

  // Clear errors
  clearErrors();

  // Gather values
  const name = val('f-name').trim();
  const email = val('f-email').trim();
  const education_level = val('f-edu');
  const branch = val('f-branch').trim();
  const career_goal = val('f-goal').trim();
  const learning_style = val('f-style');
  const daily_study_hours = parseFloat(document.getElementById('f-hours').value) || 1.5;
  const skillsRaw = val('f-skills');
  const interestsRaw = val('f-interests');

  // Validate
  let hasError = false;
  if (!name || name.length < 2) { showError('err-name', 'Name must be at least 2 characters.'); hasError = true; }
  if (!email || !email.includes('@')) { showError('err-email', 'Valid email is required.'); hasError = true; }
  if (!education_level) { showError('err-edu', 'Please select your education level.'); hasError = true; }
  if (!career_goal) { showError('err-goal', 'Career goal is required.'); hasError = true; }
  if (hasError) return;

  // Parse skills and interests
  const skills = skillsRaw.split(',').map(s => s.trim()).filter(Boolean);
  const interests = interestsRaw.split(',').map(s => s.trim()).filter(Boolean);

  // Show loading state
  const btn = document.getElementById('profile-submit-btn');
  btn.disabled = true;
  btn.querySelector('.btn-text').style.display = 'none';
  btn.querySelector('.btn-loader').style.display = 'inline';

  // Show pipeline status
  const pipelineDiv = document.getElementById('pipeline-status');
  const stepsDiv = document.getElementById('pipeline-steps');
  pipelineDiv.style.display = 'block';
  stepsDiv.innerHTML = '';

  const pipelineSteps = [
    { agent: 'Student Understanding Agent', emoji: '👤', message: 'Analyzing your profile...' },
    { agent: 'Skill Assessment Agent', emoji: '🧠', message: 'Evaluating your skills and identifying gaps...' },
    { agent: 'Roadmap Planning Agent', emoji: '🗺️', message: 'Generating your personalized learning roadmap...' },
    { agent: 'Course Recommendation Agent', emoji: '📚', message: 'Finding the best courses for your goals...' },
    { agent: 'Progress Monitoring Agent', emoji: '📈', message: 'Setting up your progress tracking...' },
  ];

  // Animate pipeline steps
  for (let i = 0; i < pipelineSteps.length; i++) {
    const step = pipelineSteps[i];
    addPipelineStep(stepsDiv, step.emoji, step.agent, step.message, 'running');
    await delay(300);
  }

  try {
    const result = await apiPost('/api/onboard', {
      name, email, education_level, branch, career_goal,
      learning_style, daily_study_hours, skills, interests
    });

    if (result.success) {
      // Mark all steps done
      stepsDiv.querySelectorAll('.step-icon').forEach(icon => {
        icon.className = 'step-icon done';
        icon.textContent = '✓';
      });

      State.studentId = result.student_id;
      State.hasProfile = true;
      State.aiMode = result.ai_mode;
      updateAIBadge(result.ai_mode);

      showToast('🎉 Profile created! Your personalized roadmap is ready.', 'success');
      await delay(1200);
      navigate('dashboard');
    } else {
      const errors = result.errors || ['An error occurred. Please try again.'];
      showToast(`❌ ${errors.join(', ')}`, 'error');
    }
  } catch (err) {
    console.error('Profile submit error:', err);
    showToast('❌ Error creating profile. Please try again.', 'error');
  } finally {
    btn.disabled = false;
    btn.querySelector('.btn-text').style.display = 'inline';
    btn.querySelector('.btn-loader').style.display = 'none';
    pipelineDiv.style.display = 'none';
  }
}

function addPipelineStep(container, emoji, agent, message, status) {
  const div = document.createElement('div');
  div.className = 'pipeline-step';
  div.innerHTML = `
    <div class="step-icon ${status}">${status === 'done' ? '✓' : status === 'running' ? '⟳' : '○'}</div>
    <div class="step-text">
      <div class="step-agent">${esc(agent)}</div>
      <div class="step-message">${esc(message)}</div>
    </div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

// ── Assessment ────────────────────────────────────────────────────────────────
async function loadAssessment() {
  showLoading('assessment-loading');
  hideEls(['assessment-content', 'assessment-empty']);

  try {
    const data = await api('/api/assessment');

    if (!data || data.error) {
      showEl('assessment-empty');
      hideLoading('assessment-loading');
      return;
    }

    renderAssessment(data);
    showEl('assessment-content');
  } catch (e) {
    showEl('assessment-empty');
  } finally {
    hideLoading('assessment-loading');
  }
}

function renderAssessment(data) {
  // Level banner
  const levelLabels = {
    beginner: '🌱 Beginner',
    intermediate: '🔧 Intermediate',
    advanced: '🚀 Advanced'
  };
  document.getElementById('assessment-level-label').textContent =
    levelLabels[data.overall_level] || '🌱 Beginner';
  document.getElementById('assessment-level-desc').textContent =
    data.level_description || '';

  // Readiness circle
  const pct = data.readiness_percentage || 0;
  document.getElementById('readiness-circle').setAttribute('stroke-dasharray', `${pct}, 100`);
  document.getElementById('readiness-pct').textContent = `${pct}%`;

  // Time to goal
  document.getElementById('assessment-ttg').textContent =
    data.estimated_time_to_goal || '—';

  // Strengths
  const strengths = data.strengths || [];
  document.getElementById('assessment-strengths').innerHTML = strengths.length > 0
    ? strengths.map(s => `
      <div class="strength-item">
        <div class="item-content">
          <div class="item-skill">${esc(s.skill || s)}</div>
          ${s.note ? `<div class="item-note">${esc(s.note)}</div>` : ''}
        </div>
        <span class="skill-badge badge-${s.level || 'beginner'}">${capitalise(s.level || 'beginner')}</span>
      </div>
    `).join('')
    : '<p class="text-muted">No strengths identified yet — complete your profile.</p>';

  // Skill Gaps
  const gaps = data.skill_gaps || [];
  document.getElementById('assessment-gaps').innerHTML = gaps.length > 0
    ? gaps.map(g => `
      <div class="gap-item">
        <div class="item-content">
          <div class="item-skill">${esc(g.skill || g)}</div>
          ${g.reason ? `<div class="item-note">${esc(g.reason)}</div>` : ''}
        </div>
        <span class="priority-badge badge-${g.priority || 'medium'}">${capitalise(g.priority || 'medium')}</span>
      </div>
    `).join('')
    : '<p class="text-muted">No gaps identified — great skills!</p>';

  // Suggestions
  const suggestions = data.improvement_suggestions || [];
  document.getElementById('assessment-suggestions').innerHTML = suggestions.length > 0
    ? suggestions.map((s, i) => `
      <div class="suggestion-item">
        <div class="suggestion-num">${i + 1}</div>
        <div>${esc(s)}</div>
      </div>
    `).join('')
    : '<p class="text-muted">Complete your profile to get improvement suggestions.</p>';
}

async function refreshAssessment() {
  const btn = document.getElementById('refresh-assessment-btn');
  btn.disabled = true;
  btn.textContent = '⏳ Refreshing...';
  try {
    const data = await apiPost('/api/assessment/refresh', {});
    renderAssessment(data);
    showToast('🧠 Skill assessment refreshed!', 'success');
  } catch (e) {
    showToast('❌ Could not refresh. Please try again.', 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = '🔄 Refresh Assessment';
  }
}

// ── Roadmap ───────────────────────────────────────────────────────────────────
async function loadRoadmap() {
  showLoading('roadmap-loading');
  hideEls(['roadmap-content', 'roadmap-empty']);

  try {
    const data = await api('/api/roadmap');

    if (!data || data.error) {
      showEl('roadmap-empty');
      hideLoading('roadmap-loading');
      return;
    }

    State.roadmapData = data;
    renderRoadmap(data);
    showEl('roadmap-content');
  } catch (e) {
    showEl('roadmap-empty');
  } finally {
    hideLoading('roadmap-loading');
  }
}

function renderRoadmap(data) {
  const phases = data.phases || [];
  const tasks = data.tasks || [];
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter(t => t.is_completed).length;
  const pct = totalTasks > 0 ? Math.round(completedTasks / totalTasks * 100) : 0;

  // Header card
  const aiMode = data.ai_mode || 'demo';
  renderAIBadge(aiMode, 'roadmap-ai-badge');

  const progBadge = document.getElementById('roadmap-progress-badge');
  if (progBadge) progBadge.textContent = `📊 ${pct}% Complete`;

  document.getElementById('roadmap-header-card').innerHTML = `
    <div class="card-body">
      <div class="roadmap-title">${esc(data.title || 'Learning Roadmap')}</div>
      <p style="color:var(--navy-70);margin-top:8px">${esc(data.description || '')}</p>
      ${data.objective ? `<p style="margin-top:6px;color:var(--navy-50);font-size:13px"><strong>Objective:</strong> ${esc(data.objective)}</p>` : ''}
      <div class="roadmap-meta">
        <div class="roadmap-meta-item">⏱️ <strong>${esc(data.estimated_duration || '—')}</strong></div>
        <div class="roadmap-meta-item">📋 <strong>${phases.length}</strong> Phases</div>
        <div class="roadmap-meta-item">✅ <strong>${completedTasks}/${totalTasks}</strong> Tasks</div>
      </div>
      <div class="roadmap-progress-bar" style="margin-top:16px">
        <div class="progress-label">
          <span>Overall Progress</span>
          <span>${pct}%</span>
        </div>
        <div class="progress-bar-track">
          <div class="progress-bar-fill" id="roadmap-main-bar" style="width:0%"></div>
        </div>
      </div>
    </div>
  `;
  setTimeout(() => {
    const bar = document.getElementById('roadmap-main-bar');
    if (bar) bar.style.width = `${pct}%`;
  }, 50);

  // Phases
  const container = document.getElementById('roadmap-phases');
  container.innerHTML = '';

  phases.forEach((phase, idx) => {
    const phaseTasks = tasks.filter(t => t.phase_index === idx);
    const phaseCompleted = phaseTasks.filter(t => t.is_completed).length;
    const phasePct = phaseTasks.length > 0 ? Math.round(phaseCompleted / phaseTasks.length * 100) : 0;

    const phaseEl = document.createElement('div');
    phaseEl.className = 'phase-card';
    phaseEl.id = `phase-${idx}`;

    const topicTasks = phaseTasks.filter(t => t.task_type === 'topic');
    const exerciseTasks = phaseTasks.filter(t => t.task_type === 'exercise');
    const projectTasks = phaseTasks.filter(t => t.task_type === 'project');

    phaseEl.innerHTML = `
      <div class="phase-header" onclick="togglePhase(${idx})">
        <div class="phase-header-left">
          <div class="phase-emoji">${phase.emoji || '📚'}</div>
          <div>
            <div class="phase-title">Phase ${phase.phase_number || idx + 1}: ${esc(phase.heading || '')}</div>
            <div class="phase-subtitle">${esc(phase.subheading || '')}</div>
            <div class="phase-progress-mini">
              <div class="progress-bar-track" style="width:200px;height:4px;margin-top:6px">
                <div class="progress-bar-fill" style="width:${phasePct}%"></div>
              </div>
            </div>
          </div>
        </div>
        <div class="phase-header-right">
          <span class="phase-pct">${phasePct}%</span>
          <span class="phase-duration">⏱️ ${esc(phase.duration || '')}</span>
          <span class="phase-toggle">▼</span>
        </div>
      </div>
      <div class="phase-body">
        ${renderPhaseSection('📖 Topics', topicTasks, 'topic')}
        ${renderPhaseSection('💪 Exercises', exerciseTasks, 'exercise')}
        ${renderPhaseSection('🏗️ Projects', projectTasks, 'project')}
        ${renderResources(phase.resources || [])}
      </div>
    `;
    container.appendChild(phaseEl);
  });

  // Auto-expand first uncompleted phase
  for (let i = 0; i < phases.length; i++) {
    const phaseTasks = tasks.filter(t => t.phase_index === i);
    const phasePct = phaseTasks.length > 0
      ? Math.round(phaseTasks.filter(t => t.is_completed).length / phaseTasks.length * 100) : 0;
    if (phasePct < 100) {
      togglePhase(i);
      break;
    }
  }
}

function renderPhaseSection(title, tasks, type) {
  if (!tasks || tasks.length === 0) return '';
  return `
    <div class="phase-section">
      <div class="phase-section-title">${title}</div>
      ${tasks.map(task => `
        <div class="task-item ${task.is_completed ? 'completed' : ''}"
             id="task-${task.id}"
             onclick="toggleTask(${task.id}, ${!task.is_completed})">
          <div class="task-checkbox ${task.is_completed ? 'checked' : ''}">
            ${task.is_completed ? '✓' : ''}
          </div>
          <span class="task-text">${esc(task.task_text)}</span>
        </div>
      `).join('')}
    </div>
  `;
}

function renderResources(resources) {
  if (!resources || resources.length === 0) return '';
  return `
    <div class="phase-section">
      <div class="phase-section-title">📎 Resources</div>
      <div style="display:flex;flex-wrap:wrap;gap:4px">
        ${resources.map(r => `
          <span class="resource-link">📄 ${esc(r)}</span>
        `).join('')}
      </div>
    </div>
  `;
}

function togglePhase(idx) {
  const card = document.getElementById(`phase-${idx}`);
  if (card) card.classList.toggle('expanded');
}

async function toggleTask(taskId, completed) {
  // Optimistic UI update
  const taskEl = document.getElementById(`task-${taskId}`);
  if (taskEl) {
    taskEl.classList.toggle('completed', completed);
    const checkbox = taskEl.querySelector('.task-checkbox');
    checkbox.classList.toggle('checked', completed);
    checkbox.textContent = completed ? '✓' : '';
  }

  try {
    const result = await apiPost('/api/task/toggle', { task_id: taskId, completed });

    if (result.success) {
      const pct = result.progress.percentage;
      const adaptation = result.adaptation;

      // Update progress badges
      const badge = document.getElementById('roadmap-progress-badge');
      if (badge) badge.textContent = `📊 ${pct}% Complete`;

      if (completed) {
        showToast(`✅ Task completed! ${adaptation.message}`, 'success');
      }

      // Refresh roadmap progress bar
      const bar = document.getElementById('roadmap-main-bar');
      if (bar) bar.style.width = `${pct}%`;

      // Update phase progress (reload roadmap data silently)
      refreshRoadmapProgress();
    }
  } catch (e) {
    // Revert on error
    if (taskEl) {
      taskEl.classList.toggle('completed', !completed);
      const checkbox = taskEl.querySelector('.task-checkbox');
      checkbox.classList.toggle('checked', !completed);
      checkbox.textContent = !completed ? '✓' : '';
    }
    showToast('❌ Could not update task. Please try again.', 'error');
  }
}

async function refreshRoadmapProgress() {
  try {
    const stats = await api('/api/progress');
    // Update phase progress bars in the DOM
    if (State.roadmapData) {
      const tasks = await api('/api/roadmap');
      State.roadmapData = tasks;
      // Update phase % labels
      const phases = tasks.phases || [];
      const allTasks = tasks.tasks || [];
      phases.forEach((_, idx) => {
        const phaseTasks = allTasks.filter(t => t.phase_index === idx);
        const pct = phaseTasks.length > 0
          ? Math.round(phaseTasks.filter(t => t.is_completed).length / phaseTasks.length * 100) : 0;
        const pctEl = document.querySelector(`#phase-${idx} .phase-pct`);
        if (pctEl) pctEl.textContent = `${pct}%`;
        const miniBar = document.querySelector(`#phase-${idx} .phase-progress-mini .progress-bar-fill`);
        if (miniBar) miniBar.style.width = `${pct}%`;
      });
    }
  } catch (e) { /* silent */ }
}

// ── Courses ───────────────────────────────────────────────────────────────────
async function loadCourses() {
  showLoading('courses-loading');
  document.getElementById('courses-grid').style.display = 'none';
  document.getElementById('courses-empty').style.display = 'none';

  try {
    const courses = await api('/api/courses');

    if (!courses || courses.length === 0) {
      showEl('courses-empty');
      hideLoading('courses-loading');
      return;
    }

    const aiMode = courses[0]?.ai_mode || 'demo';
    renderAIBadge(aiMode, 'courses-ai-badge');
    renderCourses(courses);
    showEl('courses-grid');
  } catch (e) {
    showEl('courses-empty');
  } finally {
    hideLoading('courses-loading');
  }
}

function renderCourses(courses) {
  const grid = document.getElementById('courses-grid');
  grid.innerHTML = courses.map(c => {
    const skills = Array.isArray(c.skills_covered) ? c.skills_covered : [];
    const diffClass = `diff-${(c.difficulty || 'beginner').toLowerCase()}`;
    return `
      <div class="course-card">
        <div class="course-card-top">
          <div class="course-platform">${esc(c.platform || 'Online Course')}</div>
          <div class="course-title">${esc(c.title)}</div>
          <div class="course-desc">${esc(c.description || '')}</div>
          ${c.reason ? `<div class="course-reason">${esc(c.reason)}</div>` : ''}
          <div class="course-skills">
            ${skills.slice(0, 4).map(s => `<span class="course-skill-tag">${esc(s)}</span>`).join('')}
          </div>
        </div>
        <div class="course-card-bottom">
          <span class="course-difficulty ${diffClass}">${capitalise(c.difficulty || 'beginner')}</span>
          <span class="course-duration">⏱️ ${esc(c.duration || '—')}</span>
          ${c.resource_url
            ? `<a href="${esc(c.resource_url)}" target="_blank" rel="noopener" class="btn btn-sm btn-primary">Enroll →</a>`
            : '<span class="text-muted" style="font-size:12px">Link unavailable</span>'
          }
        </div>
      </div>
    `;
  }).join('');
}

// ── Progress ──────────────────────────────────────────────────────────────────
async function loadProgress() {
  showLoading('progress-loading');
  hideEls(['progress-content', 'progress-empty']);

  try {
    const data = await api('/api/progress');

    if (!data.has_roadmap) {
      showEl('progress-empty');
      hideLoading('progress-loading');
      return;
    }

    renderProgress(data);
    showEl('progress-content');
  } catch (e) {
    showEl('progress-empty');
  } finally {
    hideLoading('progress-loading');
  }
}

function renderProgress(data) {
  // Hero
  const pct = data.percentage || 0;
  document.getElementById('prog-pct-big').textContent = `${pct}%`;
  document.getElementById('prog-title').textContent =
    data.roadmap_title || 'Learning Progress';

  setTimeout(() => {
    const bar = document.getElementById('prog-bar');
    if (bar) bar.style.width = `${pct}%`;
  }, 50);

  document.getElementById('prog-completed-count').textContent = data.completed || 0;
  document.getElementById('prog-pending-count').textContent = data.pending_count || 0;
  document.getElementById('prog-streak').textContent = data.streak_days || 0;

  const typeStats = data.type_stats || {};
  document.getElementById('prog-topics').textContent = (typeStats.topic || { completed: 0 }).completed;
  document.getElementById('prog-projects').textContent = (typeStats.project || { completed: 0 }).completed;

  // Phase progress
  const phaseProgress = data.phase_progress || [];
  document.getElementById('prog-phases').innerHTML = phaseProgress.length > 0
    ? phaseProgress.map(p => `
      <div class="phase-progress-row">
        <div class="phase-progress-label">${p.emoji || '📚'} ${esc(p.name)}</div>
        <div class="phase-progress-bar">
          <div class="phase-progress-fill" style="width:${p.percentage}%"></div>
        </div>
        <div class="phase-progress-pct">${p.percentage}%</div>
      </div>
    `).join('')
    : '<p class="text-muted">No phases yet.</p>';

  // Weekly chart
  renderWeeklyChart(data.weekly_progress || []);

  // Skills
  const skills = data.skills_improved || [];
  document.getElementById('prog-skills').innerHTML = skills.length > 0
    ? `<div class="skill-tags-preview">${skills.map(s => `<span class="skill-tag">${esc(s)}</span>`).join('')}</div>`
    : '<p class="text-muted">Complete more tasks to see skills being developed.</p>';
}

function renderWeeklyChart(weekData) {
  const container = document.getElementById('weekly-chart');
  if (!container || weekData.length === 0) return;

  const maxCount = Math.max(...weekData.map(d => d.count), 1);
  const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const today = new Date().toISOString().slice(0, 10);

  container.innerHTML = weekData.map(d => {
    const heightPct = Math.max(4, (d.count / maxCount) * 80);
    const dayName = days[new Date(d.date).getDay()];
    const isToday = d.date === today;
    return `
      <div class="week-bar-wrap">
        <div style="font-size:11px;color:var(--navy-50);font-weight:600">${d.count || ''}</div>
        <div class="week-bar ${isToday ? 'active' : ''}" style="height:${heightPct}px"></div>
        <div class="week-label">${dayName}</div>
      </div>
    `;
  }).join('');
}

// ── Coach / Chat ──────────────────────────────────────────────────────────────
let chatInitialized = false;

async function setupCoach() {
  if (!chatInitialized) {
    chatInitialized = true;
    // Load badge
    const status = await api('/api/status').catch(() => ({ ai_mode: 'demo' }));
    renderAIBadge(status.ai_mode, 'coach-ai-badge');
    State.aiMode = status.ai_mode;
  }
}

async function loadChatHistory() {
  try {
    const history = await api('/api/chat/history');
    if (history && history.length > 0) {
      const container = document.getElementById('chat-messages');
      // Clear existing messages except the initial greeting
      const messages = container.querySelectorAll('.chat-message');
      if (messages.length <= 1) {
        // Add history messages (last 10)
        history.slice(-10).forEach(msg => {
          addChatBubble(msg.role === 'user' ? 'user' : 'assistant', msg.content, false);
        });
        scrollChatToBottom();
      }
    }
  } catch (e) { /* silent */ }
}

async function sendMessage() {
  const input = document.getElementById('chat-input');
  const message = input.value.trim();
  if (!message) return;

  input.value = '';
  input.style.height = 'auto';

  // Add user message to UI
  addChatBubble('user', message);

  // Disable input
  const sendBtn = document.getElementById('chat-send-btn');
  sendBtn.disabled = true;
  input.disabled = true;

  // Add typing indicator
  const typingId = addTypingIndicator();

  try {
    const result = await apiPost('/api/chat', { message });
    removeTypingIndicator(typingId);

    // Format response text
    const formatted = formatChatResponse(result.response);
    addChatBubble('assistant', formatted, false, result.ai_mode);

    // Update suggestions
    if (result.suggestions && result.suggestions.length > 0) {
      const sugContainer = document.getElementById('chat-suggestions');
      sugContainer.innerHTML = result.suggestions.map(s =>
        `<button class="suggestion-chip" onclick="sendSuggestion(this)">${esc(s)}</button>`
      ).join('');
    }
  } catch (e) {
    removeTypingIndicator(typingId);
    addChatBubble('assistant',
      '❌ Sorry, I encountered an error. Please try again or check your connection.',
      false, 'error');
  } finally {
    sendBtn.disabled = false;
    input.disabled = false;
    input.focus();
  }
}

function sendSuggestion(btn) {
  const input = document.getElementById('chat-input');
  input.value = btn.textContent;
  sendMessage();
}

function handleChatKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function autoResizeTextarea(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}

function addChatBubble(role, content, animate = true, aiMode = null) {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `chat-message ${role === 'user' ? 'user-msg' : 'assistant-msg'}`;

  const avatar = role === 'user' ? '👤' : '🤖';
  const modeTag = aiMode && role !== 'user'
    ? `<div class="msg-mode">
        ${aiMode === 'live' ? '🤖 IBM Granite (Live)' : aiMode === 'error' ? '❌ Error' : '⚡ Demo Mode'}
       </div>`
    : '';

  div.innerHTML = `
    <div class="msg-avatar">${avatar}</div>
    <div class="msg-bubble">${content}${modeTag}</div>
  `;

  if (animate) div.style.animation = 'slideIn 0.3s ease';
  container.appendChild(div);
  scrollChatToBottom();
  return div;
}

function addTypingIndicator() {
  const container = document.getElementById('chat-messages');
  const id = `typing-${Date.now()}`;
  const div = document.createElement('div');
  div.className = 'chat-message assistant-msg';
  div.id = id;
  div.innerHTML = `
    <div class="msg-avatar">🤖</div>
    <div class="chat-typing">
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
    </div>
  `;
  container.appendChild(div);
  scrollChatToBottom();
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function scrollChatToBottom() {
  const container = document.getElementById('chat-messages');
  setTimeout(() => container.scrollTop = container.scrollHeight, 50);
}

function formatChatResponse(text) {
  if (!text) return '';
  // Convert **bold** to <strong>
  text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  // Convert numbered lists
  text = text.replace(/^(\d+)\.\s(.+)$/gm, '<div class="list-item" style="margin:4px 0;padding-left:16px">$1. $2</div>');
  // Convert bullet points
  text = text.replace(/^[-•]\s(.+)$/gm, '<li>$1</li>');
  // Wrap adjacent li's in ul
  text = text.replace(/((<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>');
  // Convert newlines to <br> in non-list context
  text = text.split('\n').map(line => {
    if (line.startsWith('<') || line === '') return line;
    return `<p>${line}</p>`;
  }).join('');
  return text;
}

// ── Toast ─────────────────────────────────────────────────────────────────────
let toastTimer;

function showToast(message, type = 'info') {
  const toast = document.getElementById('toast');
  toast.textContent = message;
  toast.className = `toast show ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove('show');
  }, 4000);
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function esc(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function val(id) {
  const el = document.getElementById(id);
  return el ? el.value : '';
}

function capitalise(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function formatEducation(level) {
  const map = {
    high_school: 'High School',
    undergraduate: 'Undergraduate',
    graduate: 'Graduate',
    postgraduate: 'Post Graduate',
    professional: 'Professional',
    self_learner: 'Self Learner'
  };
  return map[level] || capitalise(level || '');
}

function timeAgo(isoString) {
  if (!isoString) return '';
  const now = new Date();
  const then = new Date(isoString);
  const diffMs = now - then;
  const diffMin = Math.floor(diffMs / 60000);
  if (diffMin < 1) return 'just now';
  if (diffMin < 60) return `${diffMin}m ago`;
  const diffH = Math.floor(diffMin / 60);
  if (diffH < 24) return `${diffH}h ago`;
  const diffD = Math.floor(diffH / 24);
  return `${diffD}d ago`;
}

function showEl(id) {
  const el = document.getElementById(id);
  if (el) el.style.display = 'block';
}

function hideEls(ids) {
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
}

function showLoading(id) {
  const el = document.getElementById(id);
  if (el) el.style.display = 'flex';
}

function hideLoading(id) {
  const el = document.getElementById(id);
  if (el) el.style.display = 'none';
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function clearErrors() {
  document.querySelectorAll('.field-error').forEach(el => el.classList.remove('visible'));
  document.querySelectorAll('input.error, select.error').forEach(el => el.classList.remove('error'));
}

function showError(id, message) {
  const el = document.getElementById(id);
  if (el) {
    el.textContent = message;
    el.classList.add('visible');
  }
}
