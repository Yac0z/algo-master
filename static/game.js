/* ============================================================
   Arabic Morphology Game — Enhanced Multi-Mode Game Engine
   ============================================================ */

// ── Global state ────────────────────────────────────────────
let totalScore = 0;
let currentMode = null;

// Classic mode state
let classicQuestion = null;
let classicStart = 0;

// Time attack state
let taQuestions = [];
let taIndex = 0;
let taTimer = null;
let taTimeLeft = 60;
let taTotalTime = 60;
let taCorrect = 0;
let taWrong = 0;
let taPoints = 0;
let taAnswers = [];

// Word explorer state
let weId = null;
let weTotal = 0;
let weFoundWords = [];
let weHint = '';

// Pattern master state
let pmId = null;
let pmWords = [];
let pmSchemes = [];
let pmSelected = {}; // word -> scheme

// Root chain state
let rcId = null;
let rcSteps = [];
let rcCurrentStep = 0;
let rcAnswers = [];

// ── Utility ─────────────────────────────────────────────────

function getPlayer() {
    return document.getElementById('player').value.trim();
}
function getLevel() {
    return document.getElementById('level').value;
}

function showToast(message, type = 'info', duration = 3000) {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = message;
    container.appendChild(toast);
    // trigger animation
    requestAnimationFrame(() => toast.classList.add('show'));
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 400);
    }, duration);
}

function updatePlayerBar(data) {
    if (data.xp !== undefined) {
        document.getElementById('xp-display').textContent = data.xp;
        const xpInLevel = data.xp % 100;
        document.getElementById('xp-bar').style.width = xpInLevel + '%';
        document.getElementById('xp-label').textContent = `${xpInLevel} / 100 XP`;
    }
    if (data.player_level !== undefined) {
        document.getElementById('level-display').textContent = data.player_level;
    }
    if (data.streak !== undefined) {
        const streakEl = document.getElementById('streak-display');
        streakEl.textContent = data.streak;
        const pill = streakEl.closest('.streak-pill');
        pill.classList.toggle('on-fire', data.streak >= 3);
    }
    if (data.points !== undefined) {
        totalScore += data.points;
        document.getElementById('score-display').textContent = totalScore;
    }
    if (data.leveled_up) {
        showToast(`🎉 ارتقيت إلى المستوى ${data.player_level}!`, 'level-up', 4000);
    }
    if (data.new_achievements) {
        data.new_achievements.forEach(a => {
            showToast(`${escapeHtml(a.icon)} إنجاز جديد: ${escapeHtml(a.name)}<br><small>${escapeHtml(a.desc)}</small>`, 'achievement', 5000);
        });
    }
}

// ── Mode Navigation ─────────────────────────────────────────

function hideAllPanels() {
    document.querySelectorAll('.game-panel').forEach(p => p.style.display = 'none');
    document.getElementById('mode-selection').style.display = 'none';
}

function backToMenu() {
    // stop any timers
    if (taTimer) { clearInterval(taTimer); taTimer = null; }
    hideAllPanels();
    document.getElementById('mode-selection').style.display = '';
    currentMode = null;
}

function selectMode(mode) {
    currentMode = mode;
    hideAllPanels();
    const panelId = `game-${mode}`;
    const panel = document.getElementById(panelId);
    if (panel) {
        panel.style.display = '';
    }
    // initialize mode
    switch (mode) {
        case 'classic': classicNext(); break;
        case 'time-attack': resetTimeAttack(); break;
        case 'word-explorer': startWordExplorer(); break;
        case 'pattern-master': startPatternMaster(); break;
        case 'root-chain': startRootChain(); break;
        case 'achievements': loadAchievements(); break;
    }
}

// ── Load session on page load ───────────────────────────────

async function loadSession() {
    const player = getPlayer();
    if (!player) return;
    try {
        const resp = await fetch(`/api/game/session?player=${encodeURIComponent(player)}`);
        const data = await resp.json();
        if (data.ok) {
            updatePlayerBar({
                xp: data.xp,
                player_level: data.level,
                streak: data.streak,
            });
        }
    } catch (e) { /* ignore */ }
}

// ══════════════════════════════════════════════════════════════
//  1. CLASSIC QUIZ
// ══════════════════════════════════════════════════════════════

async function classicNext() {
    const choicesEl = document.getElementById('classic-choices');
    const feedbackEl = document.getElementById('classic-feedback');
    const spellContainer = document.getElementById('classic-answer-input');
    choicesEl.innerHTML = '';
    feedbackEl.textContent = '';
    feedbackEl.className = 'feedback';
    spellContainer.style.display = 'none';

    const level = getLevel();
    try {
        const resp = await fetch(`/api/game/question?level=${level}`);
        const data = await resp.json();
        if (!data.ok) {
            document.getElementById('classic-prompt').textContent = data.message || 'لا توجد أسئلة';
            return;
        }
        classicQuestion = data.question;
        classicStart = performance.now();
        document.getElementById('classic-prompt').textContent = classicQuestion.prompt;

        if (classicQuestion.type === 'spell-missing') {
            // free-text input
            spellContainer.style.display = '';
            document.getElementById('classic-spell-input').value = '';
            document.getElementById('classic-spell-input').focus();
        } else {
            // multiple choice
            const choices = classicQuestion.choices || [];
            choices.forEach(ch => {
                const btn = document.createElement('button');
                btn.className = 'choice-btn';
                btn.textContent = ch;
                btn.onclick = () => submitClassicChoice(ch, btn);
                choicesEl.appendChild(btn);
            });
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

async function submitClassicChoice(choice, btnEl) {
    const timeTaken = (performance.now() - classicStart) / 1000.0;
    const payload = {
        id: classicQuestion.id,
        choice: choice,
        player: getPlayer(),
        time: timeTaken,
        level: getLevel(),
        mode: 'classic',
    };
    if (classicQuestion.root) payload.root = classicQuestion.root;
    if (classicQuestion.derived) payload.derived = classicQuestion.derived;

    try {
        const resp = await fetch('/api/game/validate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        const j = await resp.json();
        const feedbackEl = document.getElementById('classic-feedback');

        // disable all buttons
        document.querySelectorAll('#classic-choices .choice-btn').forEach(b => {
            b.disabled = true;
            b.classList.add('disabled');
        });

        if (j.ok && j.valid) {
            feedbackEl.innerHTML = `✓ إجابة صحيحة! <strong>+${j.points} نقطة</strong>`;
            feedbackEl.className = 'feedback success';
            if (btnEl) btnEl.classList.add('correct-btn');
            updatePlayerBar(j);
        } else {
            feedbackEl.innerHTML = `✗ إجابة خاطئة — الجواب الصحيح: <strong>${escapeHtml(j.correct_answer) || '—'}</strong>`;
            feedbackEl.className = 'feedback error';
            if (btnEl) btnEl.classList.add('wrong-btn');
            updatePlayerBar({ ...j, points: 0 });
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

async function submitSpellAnswer() {
    const input = document.getElementById('classic-spell-input');
    const choice = input.value.trim();
    if (!choice) return;
    await submitClassicChoice(choice, null);
}

// ══════════════════════════════════════════════════════════════
//  2. TIME ATTACK
// ══════════════════════════════════════════════════════════════

function resetTimeAttack() {
    taQuestions = [];
    taIndex = 0;
    taCorrect = 0;
    taWrong = 0;
    taPoints = 0;
    taAnswers = [];
    taTimeLeft = 60;
    if (taTimer) { clearInterval(taTimer); taTimer = null; }
    document.getElementById('ta-prompt').textContent = '';
    document.getElementById('ta-choices').innerHTML = '';
    document.getElementById('ta-feedback').textContent = '';
    document.getElementById('ta-correct').textContent = '0';
    document.getElementById('ta-wrong').textContent = '0';
    document.getElementById('ta-points').textContent = '0';
    document.getElementById('ta-timer-label').textContent = '60';
    document.getElementById('ta-timer-bar').style.width = '100%';
    document.getElementById('ta-timer-bar').className = 'timer-bar';
    document.getElementById('ta-start-controls').style.display = '';
    document.getElementById('ta-end-controls').style.display = 'none';
}

async function startTimeAttack() {
    resetTimeAttack();
    const level = getLevel();
    try {
        const resp = await fetch(`/api/game/time-attack/start?level=${level}&count=20`);
        const data = await resp.json();
        if (!data.ok || !data.questions || data.questions.length === 0) {
            document.getElementById('ta-prompt').textContent = 'لا توجد أسئلة متاحة';
            return;
        }
        taQuestions = data.questions;
        document.getElementById('ta-start-controls').style.display = 'none';

        // start timer
        taTimeLeft = data.time_limit || 60;
        taTotalTime = taTimeLeft;
        taTimer = setInterval(() => {
            taTimeLeft--;
            document.getElementById('ta-timer-label').textContent = taTimeLeft;
            const pct = (taTimeLeft / taTotalTime) * 100;
            const bar = document.getElementById('ta-timer-bar');
            bar.style.width = pct + '%';
            if (taTimeLeft <= 10) { bar.classList.remove('warning'); bar.classList.add('danger'); }
            else if (taTimeLeft <= 20) bar.classList.add('warning');
            if (taTimeLeft <= 0) {
                clearInterval(taTimer);
                taTimer = null;
                finishTimeAttack();
            }
        }, 1000);

        showTAQuestion();
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

function showTAQuestion() {
    if (taIndex >= taQuestions.length) {
        // ran out of questions, fetch more or finish
        finishTimeAttack();
        return;
    }
    const q = taQuestions[taIndex];
    document.getElementById('ta-prompt').textContent = q.prompt;
    document.getElementById('ta-feedback').textContent = '';
    const container = document.getElementById('ta-choices');
    container.innerHTML = '';
    const start = performance.now();

    (q.choices || []).forEach(ch => {
        const btn = document.createElement('button');
        btn.className = 'choice-btn';
        btn.textContent = ch;
        btn.onclick = () => {
            const t = (performance.now() - start) / 1000.0;
            taAnswers.push({ id: q.id, choice: ch, time: t });
            // quick visual
            // we don't know the answer client-side in time-attack; just advance
            taIndex++;
            showTAQuestion();
        };
        container.appendChild(btn);
    });
}

async function finishTimeAttack() {
    if (taTimer) { clearInterval(taTimer); taTimer = null; }
    document.getElementById('ta-choices').innerHTML = '';
    document.getElementById('ta-prompt').textContent = 'انتهى الوقت!';

    try {
        const resp = await fetch('/api/game/time-attack/finish', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                player: getPlayer(),
                answers: taAnswers,
                level: getLevel(),
            }),
        });
        const j = await resp.json();
        taCorrect = j.correct || 0;
        taWrong = (j.total || 0) - taCorrect;
        taPoints = j.total_points || 0;
        document.getElementById('ta-correct').textContent = taCorrect;
        document.getElementById('ta-wrong').textContent = taWrong;
        document.getElementById('ta-points').textContent = taPoints;
        document.getElementById('ta-feedback').innerHTML =
            `<div class="ta-result">أجبت على <strong>${j.total}</strong> سؤال — <strong>${taCorrect}</strong> صحيح — <strong>${taPoints}</strong> نقطة</div>`;
        document.getElementById('ta-feedback').className = 'feedback success';
        document.getElementById('ta-end-controls').style.display = '';
        document.getElementById('ta-start-controls').style.display = 'none';

        if (j.xp !== undefined) {
            updatePlayerBar({ xp: j.xp, player_level: j.player_level, points: taPoints });
        }
        if (j.new_achievements) {
            j.new_achievements.forEach(a => {
                showToast(`${escapeHtml(a.icon)} ${escapeHtml(a.name)}`, 'achievement', 5000);
            });
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// ══════════════════════════════════════════════════════════════
//  3. WORD EXPLORER
// ══════════════════════════════════════════════════════════════

async function startWordExplorer() {
    weFoundWords = [];
    document.getElementById('we-found-words').innerHTML = '';
    document.getElementById('we-feedback').textContent = '';
    document.getElementById('we-hint').style.display = 'none';
    document.getElementById('we-guess-input').value = '';

    try {
        const resp = await fetch('/api/game/word-explorer/start');
        const data = await resp.json();
        if (!data.ok) {
            document.getElementById('we-prompt').textContent = 'لا توجد بيانات كافية';
            return;
        }
        const ch = data.challenge;
        weId = ch.id;
        weTotal = ch.total;
        weHint = ch.hint;
        document.getElementById('we-prompt').textContent = ch.prompt;
        updateExplorerProgress();
        document.getElementById('we-guess-input').focus();
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

function updateExplorerProgress() {
    const pct = weTotal > 0 ? (weFoundWords.length / weTotal) * 100 : 0;
    document.getElementById('we-progress-bar').style.width = pct + '%';
    document.getElementById('we-progress-text').textContent = `${weFoundWords.length} / ${weTotal}`;
}

async function submitExplorerGuess() {
    const input = document.getElementById('we-guess-input');
    const guess = input.value.trim();
    if (!guess) return;
    if (weFoundWords.includes(guess)) {
        showToast('هذه الكلمة مكتشفة بالفعل!', 'info');
        input.value = '';
        return;
    }
    try {
        const resp = await fetch('/api/game/word-explorer/guess', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: weId, guess }),
        });
        const j = await resp.json();
        if (j.found) {
            weFoundWords.push(guess);
            updateExplorerProgress();
            addFoundWordBubble(guess, true);
            document.getElementById('we-feedback').textContent = '✓ كلمة صحيحة!';
            document.getElementById('we-feedback').className = 'feedback success';
            if (weFoundWords.length === weTotal) {
                showToast('🎉 اكتشفت جميع المشتقات! أحسنت!', 'achievement', 4000);
            }
        } else {
            document.getElementById('we-feedback').textContent = '✗ كلمة غير موجودة';
            document.getElementById('we-feedback').className = 'feedback error';
            addFoundWordBubble(guess, false);
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
    input.value = '';
    input.focus();
}

function addFoundWordBubble(word, correct) {
    const container = document.getElementById('we-found-words');
    const bubble = document.createElement('span');
    bubble.className = `word-bubble ${correct ? 'correct' : 'wrong'}`;
    bubble.textContent = word;
    container.appendChild(bubble);
}

function showExplorerHint() {
    const hintEl = document.getElementById('we-hint');
    hintEl.style.display = '';
    hintEl.textContent = `💡 تلميح: إحدى الكلمات هي «${weHint}»`;
}

async function finishExplorer() {
    try {
        const resp = await fetch('/api/game/word-explorer/finish', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                id: weId,
                found_words: weFoundWords,
                player: getPlayer(),
            }),
        });
        const j = await resp.json();
        const fb = document.getElementById('we-feedback');
        fb.innerHTML = `<div class="ta-result">وجدت <strong>${j.correct}</strong> من <strong>${j.total}</strong> — <strong>${j.total_points}</strong> نقطة</div>`;
        if (j.missed && j.missed.length > 0) {
            fb.innerHTML += `<div class="missed-words">الكلمات الفائتة: ${j.missed.map(w => escapeHtml(w)).join('، ')}</div>`;
        }
        fb.className = 'feedback success';
        if (j.xp !== undefined) {
            updatePlayerBar({ xp: j.xp, player_level: j.player_level, points: j.total_points });
        }
        if (j.new_achievements) {
            j.new_achievements.forEach(a => showToast(`${escapeHtml(a.icon)} ${escapeHtml(a.name)}`, 'achievement', 5000));
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// enter key for explorer input
document.addEventListener('DOMContentLoaded', () => {
    const weInput = document.getElementById('we-guess-input');
    if (weInput) weInput.addEventListener('keydown', e => { if (e.key === 'Enter') submitExplorerGuess(); });
    const spellInput = document.getElementById('classic-spell-input');
    if (spellInput) spellInput.addEventListener('keydown', e => { if (e.key === 'Enter') submitSpellAnswer(); });
    const rcInput = document.getElementById('rc-answer-input');
    if (rcInput) rcInput.addEventListener('keydown', e => { if (e.key === 'Enter') submitChainStep(); });
});

// ══════════════════════════════════════════════════════════════
//  4. PATTERN MASTER
// ══════════════════════════════════════════════════════════════

async function startPatternMaster() {
    pmSelected = {};
    document.getElementById('pm-board').innerHTML = '';
    document.getElementById('pm-feedback').textContent = '';

    try {
        const resp = await fetch('/api/game/pattern-master/start');
        const data = await resp.json();
        if (!data.ok) {
            document.getElementById('pm-prompt').textContent = 'لا توجد بيانات كافية';
            return;
        }
        const ch = data.challenge;
        pmId = ch.id;
        pmWords = ch.words;
        pmSchemes = ch.schemes;

        renderPatternBoard();
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

function renderPatternBoard() {
    const board = document.getElementById('pm-board');
    board.innerHTML = '';

    pmWords.forEach(word => {
        const row = document.createElement('div');
        row.className = 'pm-row';

        const wordLabel = document.createElement('span');
        wordLabel.className = 'pm-word';
        wordLabel.textContent = word;

        const select = document.createElement('select');
        select.className = 'pm-select';
        select.dataset.word = word;
        const defaultOpt = document.createElement('option');
        defaultOpt.value = '';
        defaultOpt.textContent = '— اختر الوزن —';
        select.appendChild(defaultOpt);
        pmSchemes.forEach(s => {
            const opt = document.createElement('option');
            opt.value = s;
            opt.textContent = s;
            select.appendChild(opt);
        });
        select.onchange = () => {
            if (select.value) pmSelected[word] = select.value;
            else delete pmSelected[word];
        };

        row.appendChild(wordLabel);
        row.appendChild(select);
        board.appendChild(row);
    });
}

async function submitPatternMaster() {
    if (Object.keys(pmSelected).length < pmWords.length) {
        showToast('طابق جميع الكلمات أولاً', 'info');
        return;
    }
    try {
        const resp = await fetch('/api/game/pattern-master/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                id: pmId,
                matches: pmSelected,
                player: getPlayer(),
            }),
        });
        const j = await resp.json();
        const fb = document.getElementById('pm-feedback');
        fb.innerHTML = `<div class="ta-result">أصبت <strong>${j.correct}</strong> من <strong>${j.total}</strong> — <strong>${j.total_points}</strong> نقطة</div>`;

        // highlight correct/wrong
        if (j.correct_answers) {
            document.querySelectorAll('.pm-row').forEach(row => {
                const sel = row.querySelector('.pm-select');
                const word = sel.dataset.word;
                const correct = j.correct_answers[word];
                if (pmSelected[word] === correct) {
                    row.classList.add('pm-correct');
                } else {
                    row.classList.add('pm-wrong');
                    const hint = document.createElement('span');
                    hint.className = 'pm-hint';
                    hint.textContent = ` ← ${correct}`;
                    row.appendChild(hint);
                }
            });
        }

        fb.className = 'feedback success';
        if (j.xp !== undefined) {
            updatePlayerBar({ xp: j.xp, player_level: j.player_level, points: j.total_points });
        }
        if (j.new_achievements) {
            j.new_achievements.forEach(a => showToast(`${escapeHtml(a.icon)} ${escapeHtml(a.name)}`, 'achievement', 5000));
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// ══════════════════════════════════════════════════════════════
//  5. ROOT CHAIN
// ══════════════════════════════════════════════════════════════

async function startRootChain() {
    rcSteps = [];
    rcCurrentStep = 0;
    rcAnswers = [];
    document.getElementById('rc-feedback').textContent = '';
    document.getElementById('rc-controls').style.display = 'none';
    document.getElementById('rc-input-area').style.display = '';
    document.getElementById('rc-answer-input').value = '';

    try {
        const resp = await fetch('/api/game/root-chain/start');
        const data = await resp.json();
        if (!data.ok) {
            document.getElementById('rc-prompt').textContent = 'لا توجد بيانات كافية';
            return;
        }
        rcId = data.challenge.id;
        rcSteps = data.challenge.steps;
        renderChainDots();
        showChainStep();
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

function renderChainDots() {
    const dots = document.getElementById('rc-dots');
    dots.innerHTML = '';
    rcSteps.forEach((_, i) => {
        const dot = document.createElement('span');
        dot.className = 'chain-dot' + (i === 0 ? ' active' : '');
        dot.textContent = i + 1;
        dots.appendChild(dot);
    });
}

function showChainStep() {
    if (rcCurrentStep >= rcSteps.length) {
        submitChainAll();
        return;
    }
    const step = rcSteps[rcCurrentStep];
    document.getElementById('rc-step-label').textContent = `الخطوة ${rcCurrentStep + 1} من ${rcSteps.length}`;
    document.getElementById('rc-prompt').textContent = step.prompt;
    document.getElementById('rc-answer-input').value = '';
    document.getElementById('rc-answer-input').focus();
    document.getElementById('rc-feedback').textContent = '';

    // update dots
    document.querySelectorAll('.chain-dot').forEach((dot, i) => {
        dot.classList.toggle('active', i === rcCurrentStep);
        dot.classList.toggle('done', i < rcCurrentStep);
    });
}

function submitChainStep() {
    const input = document.getElementById('rc-answer-input');
    const answer = input.value.trim();
    if (!answer) return;
    rcAnswers.push(answer);
    rcCurrentStep++;
    showChainStep();
}

async function submitChainAll() {
    document.getElementById('rc-input-area').style.display = 'none';
    document.getElementById('rc-prompt').textContent = 'جاري التحقق...';

    try {
        const resp = await fetch('/api/game/root-chain/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                id: rcId,
                answers: rcAnswers,
                player: getPlayer(),
            }),
        });
        const j = await resp.json();
        document.getElementById('rc-prompt').textContent = 'النتيجة';
        const fb = document.getElementById('rc-feedback');
        let html = `<div class="ta-result">أصبت <strong>${j.correct}</strong> من <strong>${j.total}</strong> — <strong>${j.total_points}</strong> نقطة</div>`;
        if (j.results) {
            html += '<div class="chain-results">';
            j.results.forEach(r => {
                const icon = r.correct ? '✓' : '✗';
                const cls = r.correct ? 'correct' : 'wrong';
                html += `<div class="chain-result-item ${cls}">${icon} الخطوة ${r.step}: الجواب الصحيح «${escapeHtml(r.answer)}»</div>`;
            });
            html += '</div>';
        }
        fb.innerHTML = html;
        fb.className = 'feedback';

        // update dots
        if (j.results) {
            document.querySelectorAll('.chain-dot').forEach((dot, i) => {
                if (j.results[i]) {
                    dot.classList.add(j.results[i].correct ? 'dot-correct' : 'dot-wrong');
                }
            });
        }

        document.getElementById('rc-controls').style.display = '';

        if (j.xp !== undefined) {
            updatePlayerBar({ xp: j.xp, player_level: j.player_level, points: j.total_points });
        }
        if (j.new_achievements) {
            j.new_achievements.forEach(a => showToast(`${escapeHtml(a.icon)} ${escapeHtml(a.name)}`, 'achievement', 5000));
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// ══════════════════════════════════════════════════════════════
//  6. ACHIEVEMENTS & STATS
// ══════════════════════════════════════════════════════════════

async function loadAchievements() {
    const player = getPlayer();
    try {
        const resp = await fetch(`/api/game/achievements?player=${encodeURIComponent(player)}`);
        const data = await resp.json();
        const grid = document.getElementById('achievements-grid');
        grid.innerHTML = '';

        if (data.ok && data.achievements) {
            data.achievements.forEach(a => {
                const card = document.createElement('div');
                card.className = `achievement-card${a.unlocked ? ' unlocked' : ''}`;
                card.innerHTML = `
                    <div class="ach-icon">${escapeHtml(a.icon)}</div>
                    <div class="ach-info">
                        <strong>${escapeHtml(a.name)}</strong>
                        <small>${escapeHtml(a.desc)}</small>
                    </div>
                    ${a.unlocked ? '<span class="ach-check">✓</span>' : '<span class="ach-lock">🔒</span>'}
                `;
                grid.appendChild(card);
            });
        }

        // load session stats
        if (player) {
            const sResp = await fetch(`/api/game/session?player=${encodeURIComponent(player)}`);
            const sData = await sResp.json();
            const statsGrid = document.getElementById('session-stats-grid');
            if (sData.ok) {
                statsGrid.innerHTML = `
                    <div class="stat-card-mini"><strong>${sData.xp}</strong><small>XP</small></div>
                    <div class="stat-card-mini"><strong>${sData.level}</strong><small>المستوى</small></div>
                    <div class="stat-card-mini"><strong>${sData.total_correct}</strong><small>إجابات صحيحة</small></div>
                    <div class="stat-card-mini"><strong>${sData.total_wrong}</strong><small>إجابات خاطئة</small></div>
                    <div class="stat-card-mini"><strong>${sData.best_streak}</strong><small>أفضل سلسلة</small></div>
                    <div class="stat-card-mini"><strong>${sData.modes_played ? sData.modes_played.length : 0}</strong><small>أنماط لعبتها</small></div>
                `;
            }
        }
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// ══════════════════════════════════════════════════════════════
//  7. LEADERBOARD
// ══════════════════════════════════════════════════════════════

async function showLeaderboard(mode) {
    hideAllPanels();
    document.getElementById('game-leaderboard').style.display = '';
    // set active filter
    document.querySelectorAll('.lb-filter').forEach(b => {
        b.classList.toggle('active', b.dataset.mode === (mode || ''));
    });
    await fetchLeaderboard(mode || '');
}

async function filterLeaderboard(mode) {
    document.querySelectorAll('.lb-filter').forEach(b => {
        b.classList.toggle('active', b.dataset.mode === mode);
    });
    await fetchLeaderboard(mode);
}

async function fetchLeaderboard(mode) {
    const url = mode ? `/api/game/leaderboard?mode=${mode}` : '/api/game/leaderboard';
    try {
        const resp = await fetch(url);
        const j = await resp.json();
        const div = document.getElementById('leaderboard-content');
        if (!j.ok) { div.textContent = 'خطأ'; return; }
        const rows = j.leaderboard || [];
        if (rows.length === 0) { div.innerHTML = '<p class="empty-msg">لا يوجد سجلات بعد</p>'; return; }

        const modeLabels = {
            classic: 'كلاسيكي',
            'time-attack': 'سباق الوقت',
            'word-explorer': 'مستكشف',
            'pattern-master': 'أوزان',
            'root-chain': 'سلسلة',
        };

        let html = '<table class="lb-table"><thead><tr><th>#</th><th>اللاعب</th><th>النقاط</th><th>النمط</th><th>المستوى</th></tr></thead><tbody>';
        rows.slice(0, 20).forEach((r, i) => {
            const medal = i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : `${i + 1}`;
            html += `<tr>
                <td>${medal}</td>
                <td>${escapeHtml(r.player) || '—'}</td>
                <td><strong>${r.score}</strong></td>
                <td>${escapeHtml(modeLabels[r.mode] || r.mode) || '—'}</td>
                <td>${escapeHtml(r.level) || '—'}</td>
            </tr>`;
        });
        html += '</tbody></table>';
        div.innerHTML = html;
    } catch (e) {
        showToast('حدث خطأ في الاتصال بالخادم', 'error');
    }
}

// ── Initial setup ───────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('player').addEventListener('change', loadSession);
    loadSession();
});
