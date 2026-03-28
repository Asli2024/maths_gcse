/* ── State ────────────────────────────────────────────────────────────────── */
let numQuestions = 5;
let targetGrade  = 4;
let currentQ     = 0;
let totalAwarded = 0;
let totalAvail   = 0;
let currentMarks = 0;

/* ── Screen helper ────────────────────────────────────────────────────────── */
function showScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  const el = document.getElementById(id);
  el.classList.add('active');
}

/* ── Setup ────────────────────────────────────────────────────────────────── */
function step(field, delta) {
  if (field === 'num') {
    numQuestions = Math.min(20, Math.max(1, numQuestions + delta));
    document.getElementById('num-display').textContent = numQuestions;
  }
}

document.querySelectorAll('.grade-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.grade-btn').forEach(b => b.classList.remove('selected'));
    btn.classList.add('selected');
    targetGrade = parseInt(btn.dataset.grade);
  });
});

async function startSession() {
  showScreen('screen-loading');
  document.getElementById('loading-msg').textContent = 'Setting up your session…';

  const res = await fetch('/api/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ num_questions: numQuestions, target_grade: targetGrade }),
  });

  if (!res.ok) { alert('Failed to start session. Please try again.'); return; }

  currentQ     = 0;
  totalAwarded = 0;
  totalAvail   = 0;
  await loadQuestion();
}

/* ── Question ─────────────────────────────────────────────────────────────── */
async function loadQuestion() {
  showScreen('screen-loading');
  document.getElementById('loading-msg').textContent = 'Generating your question…';

  const res = await fetch('/api/question');
  const data = await res.json();

  if (data.done) {
    await loadAnalysis();
    return;
  }

  if (data.error) {
    // Skip and try next
    currentQ++;
    await loadQuestion();
    return;
  }

  currentQ     = data.q_num;
  currentMarks = data.marks;

  // Progress bar
  const pct = ((data.q_num - 1) / data.total) * 100;
  document.getElementById('progress-fill').style.width    = pct + '%';
  document.getElementById('progress-fill-fb').style.width = pct + '%';
  document.getElementById('progress-label').textContent    = `Q ${data.q_num} / ${data.total}`;
  document.getElementById('progress-label-fb').textContent = `Q ${data.q_num} / ${data.total}`;

  // Score badge
  updateScoreBadge();

  // Meta pills
  document.getElementById('q-topic').textContent = data.topic;
  document.getElementById('q-marks').textContent =
    `${data.marks} mark${data.marks !== 1 ? 's' : ''}`;

  const calcPill = document.getElementById('q-calc');
  if (data.calculator_allowed) {
    calcPill.textContent = '✅ Calculator allowed';
    calcPill.classList.add('allowed');
  } else {
    calcPill.textContent = '🚫 No calculator';
    calcPill.classList.remove('allowed');
  }

  // Question text
  document.getElementById('q-text').textContent = data.question;

  // Concepts
  const row = document.getElementById('concepts-row');
  row.innerHTML = '';
  (data.key_concepts || []).forEach(c => {
    const tag = document.createElement('span');
    tag.className = 'concept-tag';
    tag.textContent = c;
    row.appendChild(tag);
  });

  // Clear answer
  document.getElementById('answer-box').value = '';

  showScreen('screen-question');
}

/* ── Submit ───────────────────────────────────────────────────────────────── */
async function submitAnswer() {
  const answer = document.getElementById('answer-box').value.trim();
  showScreen('screen-loading');
  document.getElementById('loading-msg').textContent = 'Marking your answer…';

  const res = await fetch('/api/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answer: answer || '[No answer provided]' }),
  });
  const data = await res.json();

  if (data.error) { alert('Marking failed: ' + data.error); return; }

  totalAwarded += data.marks_awarded;
  totalAvail   += data.marks_available;
  updateScoreBadge();

  // Result header
  const map = {
    'Correct':           { emoji: '🌟', cls: 'correct' },
    'Mostly Correct':    { emoji: '✅', cls: 'mostly' },
    'Partially Correct': { emoji: '🔶', cls: 'partial' },
    'Incorrect':         { emoji: '❌', cls: 'incorrect' },
  };
  const r = map[data.grade_for_question] || { emoji: '📊', cls: '' };

  const header = document.getElementById('result-header');
  header.className = 'result-header ' + r.cls;
  document.getElementById('result-emoji').textContent  = r.emoji;
  document.getElementById('result-label').textContent  = data.grade_for_question;
  document.getElementById('result-marks').textContent  =
    `${data.marks_awarded} / ${data.marks_available} marks`;

  document.getElementById('fb-feedback').textContent   = data.feedback;
  document.getElementById('fb-solution').textContent   = data.worked_solution;

  const corrSection = document.getElementById('correction-section');
  const corrText    = data.correction || '';
  if (corrText.toLowerCase().includes('well done') && corrText.toLowerCase().includes('correct')) {
    corrSection.style.display = 'none';
  } else {
    corrSection.style.display = 'block';
    document.getElementById('fb-correction').textContent = corrText;
  }

  // Update progress bars for feedback screen
  const pct = (currentQ / numQuestions) * 100;
  document.getElementById('progress-fill-fb').style.width = pct + '%';
  updateScoreBadge();

  showScreen('screen-feedback');
}

async function skipQuestion() {
  showScreen('screen-loading');
  document.getElementById('loading-msg').textContent = 'Skipping…';

  // Submit empty answer
  await fetch('/api/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answer: '[Skipped]' }),
  });

  totalAvail += currentMarks;
  updateScoreBadge();
  await loadQuestion();
}

function nextQuestion() {
  loadQuestion();
}

/* ── Analysis ─────────────────────────────────────────────────────────────── */
async function loadAnalysis() {
  showScreen('screen-analysis');

  // Topic results (from session — fetch first, then animate)
  const res  = await fetch('/api/analysis');
  const data = await res.json();

  if (data.error) {
    document.getElementById('analysis-text').textContent = 'Could not load analysis.';
    return;
  }

  // Score ring animation
  const pct = data.percentage;
  document.getElementById('pct-num').textContent    = pct;
  document.getElementById('marks-summary').textContent =
    `${data.total_awarded} / ${data.total_available} marks`;

  const circumference = 2 * Math.PI * 52; // 326.7
  const offset = circumference - (pct / 100) * circumference;
  setTimeout(() => {
    document.getElementById('ring-fg').style.strokeDashoffset = offset;
  }, 100);

  // Topic rows
  const topicDiv = document.getElementById('topic-results');
  topicDiv.innerHTML = '';
  (data.results || []).forEach(r => {
    const row = document.createElement('div');
    row.className = 'topic-row';

    const strengthMap = {
      'Strong':     'strength-strong',
      'Developing': 'strength-developing',
      'Needs Work': 'strength-needs',
    };
    const cls = strengthMap[r.topic_strength] || 'strength-developing';

    row.innerHTML = `
      <span class="topic-row-name">${r.topic}</span>
      <div style="display:flex;align-items:center;gap:10px">
        <span style="color:var(--muted);font-size:.85rem">${r.marks_awarded}/${r.marks_available}</span>
        <span class="strength-badge ${cls}">${r.topic_strength}</span>
      </div>`;
    topicDiv.appendChild(row);
  });

  // Analysis text
  document.getElementById('analysis-text').textContent = data.analysis;
  document.getElementById('quote-text').textContent    = data.quote.replace(/^"|"$/g, '');
}

function updateScoreBadge() {
  const txt = `${totalAwarded} / ${totalAvail}`;
  document.getElementById('score-badge').textContent    = txt;
  document.getElementById('score-badge-fb').textContent = txt;
}

function resetApp() {
  numQuestions = 5;
  targetGrade  = 4;
  currentQ     = 0;
  totalAwarded = 0;
  totalAvail   = 0;

  document.getElementById('num-display').textContent = '5';
  document.querySelectorAll('.grade-btn').forEach(b => {
    b.classList.toggle('selected', parseInt(b.dataset.grade) === 4);
  });

  showScreen('screen-setup');
}
