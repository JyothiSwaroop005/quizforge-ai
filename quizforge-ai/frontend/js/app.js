// QuizForge AI — Frontend JS
// Connects to Flask backend at /api/*

const API_BASE = window.location.hostname === '127.0.0.1' ? 'http://127.0.0.1:5001/api' : 'http://127.0.0.1:5001/api';

// ─── State ──────────────────────────────────────────────────────
let _uploadedFile = null;
let _docId = null;        // set after successful upload
let _currentQuiz = null;  // set after quiz generation
let _currentQuizId = null;

// ─── DOM References ─────────────────────────────────────────────
const uploadZone   = document.getElementById('uploadZone');
const fileInput    = document.getElementById('fileInput');
const filePreview  = document.getElementById('filePreview');
const fileName     = document.getElementById('fileName');
const uploadStatus = document.getElementById('uploadStatus');
const generateBtn  = document.getElementById('generateBtn');
const numQuestions = document.getElementById('numQuestions');
const numQVal      = document.getElementById('numQVal');

// ─── Event Listeners ────────────────────────────────────────────
if (uploadZone) {
  uploadZone.addEventListener('dragover', e => {
    e.preventDefault();
    uploadZone.classList.add('drag-over');
  });
  uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag-over'));
  uploadZone.addEventListener('drop', e => {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });
}

if (fileInput) {
  fileInput.addEventListener('change', () => {
    if (fileInput.files[0]) handleFile(fileInput.files[0]);
  });
}

document.getElementById('browseBtn')?.addEventListener('click', () => fileInput.click());
document.getElementById('removeFileBtn')?.addEventListener('click', removeFile);
document.getElementById('submitAnswersBtn')?.addEventListener('click', checkAnswers);
document.getElementById('exportJsonBtn')?.addEventListener('click', downloadQuiz);
document.getElementById('newQuizBtn')?.addEventListener('click', resetQuiz);
generateBtn?.addEventListener('click', generateQuiz);
numQuestions?.addEventListener('input', () => { numQVal.textContent = numQuestions.value; });

// ─── File Handling ──────────────────────────────────────────────
function handleFile(file) {
  const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                   'text/plain', 'image/png', 'image/jpeg'];
  if (!allowed.includes(file.type) && !file.name.match(/\.(pdf|docx|txt|png|jpg|jpeg)$/i)) {
    showStatus('Unsupported file type. Please upload PDF, DOCX, TXT, PNG, or JPG.', 'error');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showStatus('File too large. Maximum size is 10MB.', 'error');
    return;
  }

  _uploadedFile = file;
  _docId = null; // reset until upload succeeds
  fileName.textContent = file.name;
  filePreview.style.display = 'block';
  uploadZone.style.display = 'none';

  // Auto-upload to backend
  uploadFile(file);
}

function removeFile() {
  _uploadedFile = null;
  _docId = null;
  fileInput.value = '';
  filePreview.style.display = 'none';
  uploadZone.style.display = 'block';
  hideStatus();
}

// ─── Upload to Backend ──────────────────────────────────────────
async function uploadFile(file) {
  showStatus('Uploading and extracting text…', 'loading');

  const formData = new FormData();
  formData.append('file', file);

  try {
    const res = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      body: formData,
    });

    const data = await res.json();

    if (!res.ok) {
      showStatus(data.error || 'Upload failed', 'error');
      return;
    }

    _docId = data.doc_id;
    showStatus(`✓ Extracted ${data.char_count.toLocaleString()} characters — ready to generate`, 'success');

  } catch (err) {
    showStatus(`Connection error: ${err.message}. Is the backend running on port 5000?`, 'error');
  }
}

// ─── Generate Quiz ──────────────────────────────────────────────
async function generateQuiz() {
  if (!_docId) {
    showStatus('Please upload a document first.', 'error');
    return;
  }

  const btnText    = generateBtn.querySelector('.btn-text');
  const btnLoading = generateBtn.querySelector('.btn-loading');

  btnText.style.display = 'none';
  btnLoading.style.display = 'inline';
  generateBtn.disabled = true;

  // Gather config
  const num   = parseInt(numQuestions.value);
  const bloom = document.getElementById('bloomLevel').value;
  const lang  = document.getElementById('language').value;

  // Read checked question types from checkboxes
  const typeCheckboxes = document.querySelectorAll('.checkbox-group input[type="checkbox"]');
  const types = [];
  typeCheckboxes.forEach(cb => { if (cb.checked) types.push(cb.value); });
  if (types.length === 0) types.push('mcq'); // fallback

  try {
    const res = await fetch(`${API_BASE}/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        doc_id: _docId,
        num_questions: num,
        bloom_level: bloom,
        question_types: types,
        language: lang,
      }),
    });

    const data = await res.json();

    if (!res.ok) {
      showStatus(data.error || 'Generation failed', 'error');
      return;
    }

    _currentQuiz = data.questions;
    _currentQuizId = data.quiz_id;
    renderQuiz(data.questions, lang);
    hideStatus();

  } catch (err) {
    showStatus(`Connection error: ${err.message}. Is the backend running?`, 'error');
  } finally {
    btnText.style.display = 'inline';
    btnLoading.style.display = 'none';
    generateBtn.disabled = false;
  }
}

// ─── Render Quiz ────────────────────────────────────────────────
function renderQuiz(questions, lang) {
  const output = document.getElementById('quizOutput');
  const meta   = document.getElementById('quizMeta');
  const list   = document.getElementById('questionsList');

  const bloomCounts = {};
  questions.forEach(q => bloomCounts[q.bloom] = (bloomCounts[q.bloom] || 0) + 1);
  const metaStr = Object.entries(bloomCounts)
    .map(([b, c]) => `${c} ${b}`)
    .join(' · ');

  meta.textContent = `${questions.length} questions · ${metaStr}`;

  list.innerHTML = '';
  questions.forEach((q, i) => {
    list.appendChild(renderQuestion(q, i + 1));
  });

  output.style.display = 'block';
  document.getElementById('resultsPanel').style.display = 'none';
  output.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function bloomClass(bloom) {
  return `bloom-${bloom}`;
}
function bloomLabel(bloom) {
  const map = { remember:'L1 Remember', understand:'L2 Understand', apply:'L3 Apply',
                analyze:'L4 Analyze', evaluate:'L5 Evaluate', create:'L6 Create' };
  return map[bloom] || bloom;
}

function renderQuestion(q, num) {
  const div = document.createElement('div');
  div.className = 'question-item';
  div.dataset.id = q.id;

  const meta = `
    <div class="q-meta">
      <span class="q-num">Q${num}</span>
      <span class="q-bloom ${bloomClass(q.bloom)}">${bloomLabel(q.bloom)}</span>
      <span class="q-type">${q.type.toUpperCase()}</span>
    </div>`;
  const qText = `<div class="q-text">${escapeHtml(q.text)}</div>`;

  let body = '';
  if (q.type === 'mcq') {
    body = `<div class="options">` +
      q.options.map((opt, i) => `
        <label class="option-label">
          <input type="radio" name="q${q.id}" value="${i}" />
          ${escapeHtml(opt)}
        </label>`).join('') +
      `</div>`;
  } else if (q.type === 'tf') {
    body = `<div class="tf-group">
      <label class="tf-label"><input type="radio" name="q${q.id}" value="true" /> True</label>
      <label class="tf-label"><input type="radio" name="q${q.id}" value="false" /> False</label>
    </div>`;
  } else if (q.type === 'sa') {
    body = `<textarea class="sa-input" name="q${q.id}" rows="3" placeholder="Write your answer here…"></textarea>`;
  }

  div.innerHTML = meta + qText + body;
  return div;
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

// ─── Submit & Check ─────────────────────────────────────────────
async function checkAnswers() {
  if (!_currentQuiz) return;

  // If we have a quiz_id, submit to backend for server-side scoring
  if (_currentQuizId) {
    const answers = {};
    _currentQuiz.forEach(q => {
      if (q.type === 'sa') {
        const ta = document.querySelector(`textarea[name="q${q.id}"]`);
        if (ta) answers[String(q.id)] = ta.value;
      } else {
        const selected = document.querySelector(`input[name="q${q.id}"]:checked`);
        if (selected) {
          answers[String(q.id)] = q.type === 'tf' ? selected.value : parseInt(selected.value);
        }
      }
    });

    try {
      const res = await fetch(`${API_BASE}/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ quiz_id: _currentQuizId, answers }),
      });
      const data = await res.json();
      if (res.ok) {
        showResults(data);
        highlightAnswers();
        return;
      }
    } catch (err) {
      // Fall through to client-side scoring
    }
  }

  // Client-side fallback scoring
  highlightAnswers();
  clientSideScore();
}

function highlightAnswers() {
  _currentQuiz.forEach(q => {
    const item = document.querySelector(`.question-item[data-id="${q.id}"]`);
    if (!item) return;

    if (q.type === 'mcq') {
      const labels = item.querySelectorAll('.option-label');
      labels[q.answer]?.classList.add('correct');
      const selected = item.querySelector(`input[name="q${q.id}"]:checked`);
      if (selected) {
        const val = parseInt(selected.value);
        if (val !== q.answer) selected.closest('.option-label').classList.add('wrong');
      }
    }
  });
}

function clientSideScore() {
  let correct = 0, answered = 0, skipped = 0;

  _currentQuiz.forEach(q => {
    const item = document.querySelector(`.question-item[data-id="${q.id}"]`);
    if (!item || q.type === 'sa') return;

    const selected = item.querySelector(`input[name="q${q.id}"]:checked`);
    if (!selected) { skipped++; return; }

    answered++;
    if (q.type === 'mcq') {
      if (parseInt(selected.value) === q.answer) correct++;
    } else if (q.type === 'tf') {
      if ((selected.value === 'true') === q.answer) correct++;
    }
  });

  const total = _currentQuiz.filter(q => q.type !== 'sa').length;
  const pct   = total > 0 ? Math.round((correct / total) * 100) : 0;
  showResultsPanel(pct, correct, total, skipped);
}

function showResults(data) {
  const pct = data.percentage;
  const parts = data.score.split('/');
  const correct = parseInt(parts[0]);
  const total = parseInt(parts[1]);
  const skipped = total - data.results.filter(r => r.user_answer !== null).length;
  showResultsPanel(pct, correct, total, skipped);
}

function showResultsPanel(pct, correct, total, skipped) {
  const panel = document.getElementById('resultsPanel');
  panel.style.display = 'block';
  panel.innerHTML = `
    <div style="font-family:var(--font-serif);font-size:1.4rem;font-weight:700;margin-bottom:0.4rem;">
      ${pct}% — ${pct >= 80 ? '🎉 Excellent!' : pct >= 60 ? '👍 Good job!' : '📚 Keep reviewing!'}
    </div>
    <div style="font-size:0.875rem;color:var(--muted);">
      ${correct} / ${total} correct &nbsp;·&nbsp; ${skipped} unanswered &nbsp;·&nbsp;
      Short answer questions not auto-graded.
    </div>`;
  panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ─── Export ─────────────────────────────────────────────────────
function downloadQuiz() {
  if (!_currentQuiz) return;
  const data = JSON.stringify({
    quiz_id: _currentQuizId,
    quiz: _currentQuiz,
    generated_at: new Date().toISOString()
  }, null, 2);
  const blob = new Blob([data], { type: 'application/json' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href = url; a.download = 'quizforge_quiz.json'; a.click();
  URL.revokeObjectURL(url);
}

function resetQuiz() {
  document.getElementById('quizOutput').style.display = 'none';
  _currentQuiz = null;
  _currentQuizId = null;
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ─── Status Messages ────────────────────────────────────────────
function showStatus(msg, type) {
  uploadStatus.textContent = msg;
  uploadStatus.className = `upload-status status-${type}`;
  uploadStatus.style.display = 'block';
}

function hideStatus() {
  uploadStatus.style.display = 'none';
}

// ─── Scroll Reveal ──────────────────────────────────────────────
const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.style.opacity = '1';
      e.target.style.transform = 'translateY(0)';
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.step, .feature-card, .tech-item').forEach(el => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(16px)';
  el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
  observer.observe(el);
});
