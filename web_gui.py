# -*- coding: utf-8 -*-
"""
Web GUI for the Arabic Morphological Engine using Flask.
Provides full Arabic/RTL support through HTML5 and CSS.

Usage:
    python3 web_gui.py
    Then open http://localhost:5000 in your browser
"""

import os
import random
import json
import re
import time
import logging
from flask import Flask, render_template, request, jsonify
from avl_tree import AVLTree
from hash_table import HashTable, Scheme
from morphology import MorphologyEngine, strip_tashkeel

logger = logging.getLogger(__name__)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOTS_FILE = os.path.join(BASE_DIR, "data", "roots.txt")
SCHEMES_FILE = os.path.join(BASE_DIR, "data", "schemes.txt")

# Initialize Flask app
app = Flask(__name__)
app.json.ensure_ascii = False  # Support Arabic in JSON

# Initialize game cache once at startup
app._game_cache = {}

# Cache expiry time (seconds) — entries older than this are cleaned up
GAME_CACHE_TTL = 3600  # 1 hour

# Initialize data structures
tree = AVLTree()
table = HashTable()
engine = None

def init_data():
    """Initialize data from files."""
    global engine
    n_roots = tree.load_from_file(ROOTS_FILE)
    n_schemes = table.load_from_file(SCHEMES_FILE)
    engine = MorphologyEngine(tree, table)
    return n_roots, n_schemes


def _rewrite_roots_file():
    """Rewrite roots.txt from the current AVL tree contents."""
    try:
        roots = tree.get_all_roots()
        with open(ROOTS_FILE, 'w', encoding='utf-8') as f:
            # f.write('# Fichier de racines arabes trilitères\n')
            # f.write('# Une racine par ligne\n')
            for r in roots:
                f.write(r + '\n')
    except Exception as e:
        logger.error(f"Failed to rewrite roots file: {e}")


def _rewrite_schemes_file():
    """Rewrite schemes.txt from the current hash table contents."""
    try:
        schemes = table.get_all()
        with open(SCHEMES_FILE, 'w', encoding='utf-8') as f:
            f.write('# Fichier des schèmes morphologiques arabes\n')
            f.write('# Format : nom_schème|description|catégorie\n')
            f.write('#\n')
            f.write('# Les lettres ف (fa), ع (ain), ل (lam) servent de marqueurs\n')
            f.write('# pour les 1ère, 2ème et 3ème lettres de la racine trilitère.\n')
            f.write('#\n')
            for s in schemes:
                f.write(f'{s.name}|{s.description}|{s.category}\n')
    except Exception as e:
        logger.error(f"Failed to rewrite schemes file: {e}")


def ensure_engine():
    """Ensure the morphology engine is initialized."""
    global engine
    if engine is None:
        init_data()


# Leaderboard persistence
LEADERBOARD_FILE = os.path.join(BASE_DIR, 'data', 'leaderboard.json')


def load_leaderboard():
    try:
        if not os.path.exists(LEADERBOARD_FILE):
            return []
        with open(LEADERBOARD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def save_leaderboard(board):
    try:
        os.makedirs(os.path.dirname(LEADERBOARD_FILE), exist_ok=True)
        with open(LEADERBOARD_FILE, 'w', encoding='utf-8') as f:
            json.dump(board, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save leaderboard: {e}")


def _sanitize_player_name(name: str) -> str:
    """Sanitize player name to prevent stored XSS."""
    # Strip HTML tags and limit length
    clean = re.sub(r'<[^>]*>', '', name)
    return clean[:50].strip()


def _record_leaderboard(player: str, score: int, mode: str = 'classic', level: str = 'easy', **extra):
    """Record a leaderboard entry (deduplicates the save pattern)."""
    if not player or score <= 0:
        return
    board = load_leaderboard()
    entry = {
        'player': _sanitize_player_name(player),
        'score': score,
        'mode': mode,
        'when': int(time.time()),
        **extra,
    }
    if level:
        entry['level'] = level
    board.append(entry)
    board = sorted(board, key=lambda x: x.get('score', 0), reverse=True)[:50]
    save_leaderboard(board)


def _is_arabic(text: str) -> bool:
    """Check if all characters in text are Arabic letters."""
    return bool(text) and all('\u0600' <= c <= '\u06FF' or '\u0750' <= c <= '\u077F' for c in text)


def _cleanup_game_cache():
    """Remove expired entries from the game cache."""
    now = time.time()
    expired = [k for k, v in app._game_cache.items()
               if now - v.get('created', 0) > GAME_CACHE_TTL]
    for k in expired:
        app._game_cache.pop(k, None)


# Cached candidates for game questions
_candidates_cache = None
_candidates_cache_time = 0
CANDIDATES_CACHE_TTL = 60  # seconds


def _get_candidates():
    """Build list of (root_word, derivations) for game questions. Cached."""
    global _candidates_cache, _candidates_cache_time
    now = time.time()
    if _candidates_cache is not None and (now - _candidates_cache_time) < CANDIDATES_CACHE_TTL:
        return _candidates_cache
    nodes = [n for n in tree.inorder()]
    candidates = []
    for n in nodes:
        derivs = engine.generate_all_derivatives(n.root_word)
        if derivs:
            candidates.append((n.root_word, derivs))
    _candidates_cache = candidates
    _candidates_cache_time = now
    return candidates


def _generate_question_for_level(level: str):
    """Generate a question according to level:
    - easy: pick-derived (choose correct derived word for a root)
    - medium: match-root (given derived, pick correct root)
    - hard: spell-missing (derived with one missing letter; user fills)
    """
    candidates = _get_candidates()
    if not candidates:
        return None

    if level == 'easy':
        root_word, derivs = random.choice(candidates)
        correct_scheme, correct_word = random.choice(derivs)
        pool = [w for r, dl in candidates for _, w in dl if w != correct_word]
        distractors = random.sample(pool, k=min(3, len(pool))) if pool else []
        choices = distractors + [correct_word]
        random.shuffle(choices)
        return {
            'type': 'pick-derived',
            'prompt': f'اختر المشتق الصحيح للجذر «{root_word}»',
            'root': root_word,
            'choices': choices,
            'answer': correct_word,
        }

    if level == 'medium':
        # pick a derived word and ask which root it comes from
        root_word, derivs = random.choice(candidates)
        scheme, derived = random.choice(derivs)
        pool_roots = [r for r, _ in candidates if r != root_word]
        distractors = random.sample(pool_roots, k=min(3, len(pool_roots))) if pool_roots else []
        choices = distractors + [root_word]
        random.shuffle(choices)
        return {
            'type': 'match-root',
            'prompt': f'أي جذر أنتج الكلمة «{derived}»؟',
            'derived': derived,
            'choices': choices,
            'answer': root_word,
        }

    # hard: spell-missing
    root_word, derivs = random.choice(candidates)
    scheme, derived = random.choice(derivs)
    if len(derived) <= 2:
        # fallback to pick-derived
        return _generate_question_for_level('easy')
    # remove one character in the middle
    idx = len(derived) // 2
    masked = derived[:idx] + '◌' + derived[idx+1:]
    return {
        'type': 'spell-missing',
        'prompt': f'أكمل الكلمة المفقودة: «{masked}»',
        'masked': masked,
        'answer': derived,
        'root': root_word,
    }


# ── Sub-game generators ──────────────────────────────────────────────

def _generate_time_attack_batch(level: str, count: int = 10):
    """Generate a batch of quick-fire questions for time-attack mode."""
    questions = []
    for _ in range(count):
        q = _generate_question_for_level(level)
        if q:
            questions.append(q)
    return questions


def _generate_word_explorer_challenge():
    """Generate a word explorer challenge: given a root, player must
    find as many valid derivatives as possible."""
    candidates = _get_candidates()
    if not candidates:
        return None
    root_word, derivs = random.choice(candidates)
    # all valid derived words (unique)
    valid_words = list({w for _, w in derivs})
    # pick a hint (one word revealed)
    hint = random.choice(valid_words) if valid_words else ''
    return {
        'type': 'word-explorer',
        'root': root_word,
        'total': len(valid_words),
        'valid_words': valid_words,       # stored server-side
        'hint': hint,
        'prompt': f'اكتشف أكبر عدد ممكن من مشتقات الجذر «{root_word}» ({len(valid_words)} كلمة متاحة)',
    }


def _generate_pattern_master_challenge():
    """Generate a pattern-master challenge: match 5 words to their schemes."""
    candidates = _get_candidates()
    if not candidates:
        return None
    # pick 5 unique (word, scheme) pairs from different roots if possible
    all_pairs = []
    for root_word, derivs in candidates:
        for scheme, word in derivs:
            all_pairs.append({'word': word, 'scheme': scheme, 'root': root_word})
    if len(all_pairs) < 4:
        return None
    selected = random.sample(all_pairs, k=min(5, len(all_pairs)))
    # the words and schemes (shuffled separately)
    words = [p['word'] for p in selected]
    schemes = [p['scheme'] for p in selected]
    random.shuffle(schemes)
    # answer map: word -> scheme
    answer_map = {p['word']: p['scheme'] for p in selected}
    return {
        'type': 'pattern-master',
        'words': words,
        'schemes': schemes,
        'answer_map': answer_map,
        'prompt': 'طابق كل كلمة مع وزنها الصرفي الصحيح',
    }


def _generate_root_chain_challenge():
    """Root Chain: given a derived word, find the root, then the system gives
    a new root that shares a letter with the previous root → derive a word."""
    candidates = _get_candidates()
    if not candidates or len(candidates) < 3:
        return None
    # build chain of 5 steps
    chain = []
    used_roots = set()
    current_root, derivs = random.choice(candidates)
    used_roots.add(current_root)
    _, start_word = random.choice(derivs)
    chain.append({
        'step': 1,
        'type': 'find-root',
        'word': start_word,
        'answer': current_root,
        'prompt': f'ما هو جذر الكلمة «{start_word}»؟',
    })
    for step_num in range(2, 6):
        # find a root sharing a letter with current
        shared = [r for r, d in candidates if r != current_root and r not in used_roots
                  and any(c in r for c in current_root)]
        if not shared:
            break
        next_root = random.choice(shared)
        used_roots.add(next_root)
        next_derivs = [d for r, dl in candidates if r == next_root for d in dl]
        if not next_derivs:
            break
        scheme, word = random.choice(next_derivs)
        if step_num % 2 == 0:
            # derive step
            chain.append({
                'step': step_num,
                'type': 'derive-word',
                'root': next_root,
                'scheme': scheme,
                'answer': word,
                'prompt': f'اشتق كلمة من الجذر «{next_root}» على وزن «{scheme}»',
            })
        else:
            chain.append({
                'step': step_num,
                'type': 'find-root',
                'word': word,
                'answer': next_root,
                'prompt': f'ما هو جذر الكلمة «{word}»؟',
            })
        current_root = next_root
    return {
        'type': 'root-chain',
        'chain': chain,
        'total_steps': len(chain),
        'prompt': 'سلسلة الجذور — أكمل جميع الخطوات!',
    }


# ── Achievement definitions ──────────────────────────────────────────

ACHIEVEMENTS = {
    'first_correct': {'name': 'البداية', 'desc': 'أجب على أول سؤال بشكل صحيح', 'icon': '⭐'},
    'streak_5': {'name': 'خمسة على التوالي', 'desc': 'أجب على 5 أسئلة متتالية بشكل صحيح', 'icon': '🔥'},
    'streak_10': {'name': 'عشرة على التوالي', 'desc': 'أجب على 10 أسئلة متتالية بشكل صحيح', 'icon': '💎'},
    'speed_demon': {'name': 'سريع البرق', 'desc': 'أجب في أقل من ثانيتين', 'icon': '⚡'},
    'time_attack_20': {'name': 'محارب الوقت', 'desc': 'احصل على 20+ نقطة في سباق الوقت', 'icon': '⏱️'},
    'explorer_all': {'name': 'المستكشف', 'desc': 'اكتشف جميع مشتقات جذر واحد', 'icon': '🧭'},
    'pattern_perfect': {'name': 'خبير الأوزان', 'desc': 'طابق جميع الأوزان بشكل صحيح', 'icon': '🏆'},
    'chain_complete': {'name': 'سلسلة كاملة', 'desc': 'أكمل سلسلة جذور كاملة', 'icon': '🔗'},
    'score_100': {'name': 'المئوية', 'desc': 'اجمع 100 نقطة', 'icon': '💯'},
    'score_500': {'name': 'نصف الألف', 'desc': 'اجمع 500 نقطة', 'icon': '🥇'},
    'all_levels': {'name': 'متعدد المستويات', 'desc': 'العب في جميع المستويات', 'icon': '🎯'},
    'all_modes': {'name': 'لاعب شامل', 'desc': 'العب جميع أنماط اللعب', 'icon': '🎮'},
}


# ── Player sessions (in-memory) ─────────────────────────────────────

_player_sessions = {}


def _get_session(player: str):
    if player not in _player_sessions:
        _player_sessions[player] = {
            'xp': 0,
            'level': 1,
            'streak': 0,
            'best_streak': 0,
            'total_correct': 0,
            'total_wrong': 0,
            'total_games': 0,
            'achievements': [],
            'modes_played': set(),
            'levels_played': set(),
        }
    return _player_sessions[player]


def _add_xp(session, points):
    session['xp'] += points
    # level up every 100 XP
    new_level = 1 + session['xp'] // 100
    leveled_up = new_level > session['level']
    session['level'] = new_level
    return leveled_up


def _check_achievements(session, context=None):
    """Check and award new achievements. Returns list of newly unlocked."""
    context = context or {}
    new_badges = []

    def _award(key):
        if key not in session['achievements']:
            session['achievements'].append(key)
            new_badges.append(ACHIEVEMENTS[key])

    if session['total_correct'] >= 1:
        _award('first_correct')
    if session['streak'] >= 5:
        _award('streak_5')
    if session['streak'] >= 10:
        _award('streak_10')
    if context.get('time', 99) < 2.0 and context.get('correct'):
        _award('speed_demon')
    if context.get('mode') == 'time-attack' and context.get('score', 0) >= 20:
        _award('time_attack_20')
    if context.get('explorer_complete'):
        _award('explorer_all')
    if context.get('pattern_perfect'):
        _award('pattern_perfect')
    if context.get('chain_complete'):
        _award('chain_complete')
    total_score = session['xp']
    if total_score >= 100:
        _award('score_100')
    if total_score >= 500:
        _award('score_500')
    if len(session.get('levels_played', set())) >= 3:
        _award('all_levels')
    if len(session.get('modes_played', set())) >= 4:
        _award('all_modes')

    return new_badges


def _compute_points(level, time_taken, streak):
    """Compute points with streak multiplier."""
    base = {'easy': 10, 'medium': 20, 'hard': 30}.get(level, 10)
    # time bonus
    if time_taken > 0:
        bonus = max(0, int(max(0, 5 - time_taken)))
        base += bonus
    # streak multiplier: 1.0, 1.5x at 3, 2x at 5, 3x at 10
    if streak >= 10:
        multiplier = 3.0
    elif streak >= 5:
        multiplier = 2.0
    elif streak >= 3:
        multiplier = 1.5
    else:
        multiplier = 1.0
    return int(base * multiplier)

# Routes
@app.route('/')
def index():
    """Main page."""
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    """Get system statistics."""
    return jsonify({
        'roots_count': tree.size,
        'schemes_count': table.count,
        'possible_derivations': tree.size * table.count,
        'roots_loaded': sum(1 for _ in tree.inorder()),
    })

@app.route('/api/roots')
def get_roots():
    """Get all roots with their validated derived words and frequencies."""
    roots = []
    for node in tree.inorder():
        derived_details = []
        for w in node.derived_words:
            derived_details.append({
                'word': w,
                'frequency': node.frequency.get(w, 0)
            })
        roots.append({
            'word': node.root_word,
            'derivations_count': len(node.derived_words),
            'derivations': node.derived_words,
            'derived_details': derived_details
        })
    return jsonify(roots)

@app.route('/api/schemes')
def get_schemes():
    """Get all schemes."""
    schemes = []
    for scheme in table.get_all():
        schemes.append({
            'name': scheme.name,
            'category': scheme.category,
            'description': scheme.description
        })
    return jsonify(schemes)

@app.route('/api/search-root', methods=['POST'])
def search_root():
    """Search for a root."""
    data = request.get_json(silent=True) or {}
    root_word = data.get('root', '').strip()
    
    if not root_word:
        return jsonify({'found': False, 'message': 'أدخل جذرًا للبحث'})
    
    node = tree.search(root_word)
    if node:
        derived_details = []
        for w in node.derived_words:
            derived_details.append({
                'word': w,
                'frequency': node.frequency.get(w, 0)
            })
        return jsonify({
            'found': True,
            'root': node.root_word,
            'derivations_count': len(node.derived_words),
            'derivations': node.derived_words,
            'derived_details': derived_details
        })
    return jsonify({'found': False, 'message': f'الجذر "{root_word}" غير موجود'})

@app.route('/api/search-scheme', methods=['POST'])
def search_scheme():
    """Search for a scheme."""
    data = request.get_json(silent=True) or {}
    scheme_name = data.get('scheme', '').strip()
    
    if not scheme_name:
        return jsonify({'found': False, 'message': 'أدخل اسم الوزن'})
    
    scheme = table.search(scheme_name)
    if scheme:
        return jsonify({
            'found': True,
            'name': scheme.name,
            'category': scheme.category,
            'description': scheme.description
        })
    return jsonify({'found': False, 'message': f'الوزن "{scheme_name}" غير موجود'})

@app.route('/api/generate-word', methods=['POST'])
def generate_word():
    """Generate a word from root and scheme."""
    data = request.get_json(silent=True) or {}
    root = data.get('root', '').strip()
    scheme = data.get('scheme', '').strip()
    
    if not root or not scheme:
        return jsonify({'success': False, 'message': 'أدخل جذرًا ووزنًا'})
    
    derived = engine.generate_word(root, scheme)
    if derived:
        return jsonify({'success': True, 'result': derived})
    return jsonify({'success': False, 'message': 'فشل الاشتقاق'})

@app.route('/api/identify-word', methods=['POST'])
def identify_word():
    """Identify word roots and schemes."""
    data = request.get_json(silent=True) or {}
    word = data.get('word', '').strip()
    
    if not word:
        return jsonify({'found': False, 'message': 'أدخل كلمة للتحليل'})
    
    results = engine.identify_word(word)
    if results:
        return jsonify({
            'found': True,
            'word': word,
            'results': [{'root': r[0], 'scheme': r[1]} for r in results]
        })
    return jsonify({'found': False, 'message': f'لم يتم العثور على نتائج للكلمة "{word}"'})

@app.route('/api/add-root', methods=['POST'])
def add_root():
    """Add a new root."""
    global _candidates_cache
    data = request.get_json(silent=True) or {}
    root = data.get('root', '').strip()
    
    if not root:
        return jsonify({'success': False, 'message': 'أدخل جذرًا'})
    
    root_clean = strip_tashkeel(root)
    if len(root_clean) != 3:
        return jsonify({'success': False, 'message': 'الجذر يجب أن يكون ثلاثي الأحرف'})
    
    if not _is_arabic(root_clean):
        return jsonify({'success': False, 'message': 'الجذر يجب أن يحتوي على أحرف عربية فقط'})
    
    if tree.insert(root_clean):
        _candidates_cache = None  # invalidate cache
        # Persist to file
        try:
            with open(ROOTS_FILE, 'a', encoding='utf-8') as f:
                f.write(root_clean + '\n')
        except Exception as e:
            logger.error(f"Failed to append root to file: {e}")
        return jsonify({'success': True, 'message': f'تمت إضافة الجذر "{root_clean}"'})
    return jsonify({'success': False, 'message': f'الجذر "{root_clean}" موجود مسبقًا'})

@app.route('/api/delete-root', methods=['POST'])
def delete_root():
    """Delete a root and persist to file."""
    global _candidates_cache
    data = request.get_json(silent=True) or {}
    root = data.get('root', '').strip()
    
    if tree.delete(root):
        _candidates_cache = None  # invalidate cache
        _rewrite_roots_file()
        return jsonify({'success': True, 'message': f'تم حذف الجذر "{root}"'})
    return jsonify({'success': False, 'message': f'الجذر "{root}" غير موجود'})


@app.route('/api/delete-scheme', methods=['POST'])
def delete_scheme():
    """Delete a scheme and persist to file."""
    global _candidates_cache
    data = request.get_json(silent=True) or {}
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'success': False, 'message': 'أدخل اسم الوزن'})
    if table.delete(name):
        _candidates_cache = None  # invalidate cache
        _rewrite_schemes_file()
        return jsonify({'success': True, 'message': f'تم حذف الوزن "{name}"'})
    return jsonify({'success': False, 'message': f'الوزن "{name}" غير موجود'})


@app.route('/api/delete-derived', methods=['POST'])
def delete_derived():
    """Delete a derived word from a root node."""
    data = request.get_json(silent=True) or {}
    root_word = data.get('root', '').strip()
    derived_word = data.get('derived', '').strip()
    if not root_word or not derived_word:
        return jsonify({'success': False, 'message': 'أدخل الجذر والمشتق'})
    node = tree.search(root_word)
    if not node:
        return jsonify({'success': False, 'message': f'الجذر "{root_word}" غير موجود'})
    if derived_word in node.derived_words:
        node.derived_words.remove(derived_word)
        node.frequency.pop(derived_word, None)
        return jsonify({'success': True, 'message': f'تم حذف المشتق "{derived_word}" من الجذر "{root_word}"'})
    return jsonify({'success': False, 'message': f'المشتق "{derived_word}" غير موجود في الجذر "{root_word}"'})

@app.route('/api/add-scheme', methods=['POST'])
def add_scheme():
    """Add a new scheme."""
    global _candidates_cache
    data = request.get_json(silent=True) or {}
    name = data.get('name', '').strip()
    desc = data.get('description', '').strip().replace('|', '—')  # sanitize pipe chars
    category = data.get('category', 'noun').replace('|', '—')
    
    if not name:
        return jsonify({'success': False, 'message': 'أدخل اسم الوزن'})
    
    name = name.replace('|', '—')  # sanitize pipe in name too
    
    scheme = Scheme(name, desc, category)
    if table.insert(name, scheme):
        _candidates_cache = None  # invalidate cache
        # Persist to file
        try:
            with open(SCHEMES_FILE, 'a', encoding='utf-8') as f:
                f.write(f'{name}|{desc}|{category}\n')
        except Exception as e:
            logger.error(f"Failed to append scheme to file: {e}")
        return jsonify({'success': True, 'message': f'تمت إضافة الوزن "{name}"'})
    return jsonify({'success': False, 'message': f'الوزن "{name}" موجود مسبقًا'})


@app.route('/api/game/leaderboard')
def game_leaderboard():
    board = load_leaderboard()
    mode = request.args.get('mode', '')
    if mode:
        board = [e for e in board if e.get('mode', 'classic') == mode]
    return jsonify({'ok': True, 'leaderboard': board})


@app.route('/game')
def game_page():
    """Game page with multiple sub-games."""
    ensure_engine()
    return render_template('game.html')


@app.route('/api/game/question')
def game_question():
    """Return a single question (pick derived word for a root)."""
    ensure_engine()
    _cleanup_game_cache()  # periodic cleanup
    level = request.args.get('level', 'easy')
    q = _generate_question_for_level(level)
    if not q:
        return jsonify({'ok': False, 'message': 'No questions available'})
    # attach id and timestamp
    qid = f"{int(time.time()*1000)}:{random.randint(1000,9999)}"
    # do not send answer to client
    answer = q.pop('answer', None)
    q['id'] = qid
    q['level'] = level
    # store temporary answers in-memory
    app._game_cache[qid] = {'answer': answer, 'created': time.time()}
    return jsonify({'ok': True, 'question': q})


@app.route('/api/game/validate', methods=['POST'])
def game_validate():
    """Validate the chosen answer for a question."""
    ensure_engine()
    data = request.get_json(silent=True) or {}
    qid = data.get('id')
    choice = data.get('choice', '').strip()
    player = data.get('player', '').strip()
    time_taken = float(data.get('time', 0))
    level = data.get('level', 'easy')
    mode = data.get('mode', 'classic')

    # check cache — use get instead of pop to avoid race on double-submit
    if not qid or qid not in app._game_cache:
        # question expired or double-submit — reject gracefully
        return jsonify({'ok': True, 'valid': False, 'points': 0,
                        'correct_answer': None, 'streak': 0,
                        'message': 'Question expired or already answered'})

    entry = app._game_cache.pop(qid)
    correct = entry.get('answer')
    valid = (choice == correct)

    # session tracking
    session = _get_session(player) if player else None
    streak = 0
    new_achievements = []
    leveled_up = False

    if session:
        session['modes_played'].add(mode)
        session['levels_played'].add(level)
        if valid:
            session['streak'] += 1
            session['total_correct'] += 1
        else:
            session['streak'] = 0
            session['total_wrong'] += 1
        streak = session['streak']

    # scoring with streak multiplier
    points = 0
    if valid:
        points = _compute_points(level, time_taken, streak)

    if session and valid:
        leveled_up = _add_xp(session, points)
        new_achievements = _check_achievements(session, {
            'time': time_taken, 'correct': True, 'mode': mode,
        })

    # persist to leaderboard if player provided
    _record_leaderboard(player, points, mode=mode, level=level, time=time_taken)

    result = {
        'ok': True,
        'valid': valid,
        'points': points,
        'correct_answer': correct if not valid else None,
        'streak': streak,
    }
    if session:
        result['xp'] = session['xp']
        result['player_level'] = session['level']
        result['best_streak'] = session['best_streak']
        if streak > session['best_streak']:
            session['best_streak'] = streak
            result['best_streak'] = streak
        if leveled_up:
            result['leveled_up'] = True
        if new_achievements:
            result['new_achievements'] = new_achievements
    return jsonify(result)


# ── Time Attack endpoints ────────────────────────────────────────────

@app.route('/api/game/time-attack/start')
def time_attack_start():
    """Start a time-attack session: returns a batch of questions."""
    ensure_engine()
    level = request.args.get('level', 'easy')
    count = int(request.args.get('count', 10))
    batch = _generate_time_attack_batch(level, count)
    if not batch:
        return jsonify({'ok': False, 'message': 'No questions available'})
    # cache all answers
    questions_out = []
    for q in batch:
        qid = f"ta:{int(time.time()*1000)}:{random.randint(1000,9999)}"
        answer = q.pop('answer', None)
        q['id'] = qid
        q['level'] = level
        app._game_cache[qid] = {'answer': answer, 'created': time.time()}
        questions_out.append(q)
    return jsonify({'ok': True, 'questions': questions_out, 'time_limit': 60})


@app.route('/api/game/time-attack/finish', methods=['POST'])
def time_attack_finish():
    """Finish a time-attack round and record results."""
    ensure_engine()
    data = request.get_json(silent=True) or {}
    player = data.get('player', '').strip()
    answers = data.get('answers', [])  # [{id, choice, time}]
    level = data.get('level', 'easy')
    total_points = 0
    correct_count = 0

    for ans in answers:
        qid = ans.get('id')
        choice = ans.get('choice', '').strip()
        t = float(ans.get('time', 0))
        if qid in app._game_cache:
            entry = app._game_cache.pop(qid)
            if choice == entry.get('answer'):
                correct_count += 1
                total_points += _compute_points(level, t, correct_count)

    session = _get_session(player) if player else None
    new_achievements = []
    if session:
        session['modes_played'].add('time-attack')
        session['levels_played'].add(level)
        session['total_correct'] += correct_count
        _add_xp(session, total_points)
        new_achievements = _check_achievements(session, {
            'mode': 'time-attack', 'score': total_points,
        })

    _record_leaderboard(player, total_points, mode='time-attack', level=level,
                        correct=correct_count, total=len(answers))

    result = {
        'ok': True, 'total_points': total_points,
        'correct': correct_count, 'total': len(answers),
    }
    if session:
        result['xp'] = session['xp']
        result['player_level'] = session['level']
        if new_achievements:
            result['new_achievements'] = new_achievements
    return jsonify(result)


# ── Word Explorer endpoints ──────────────────────────────────────────

@app.route('/api/game/word-explorer/start')
def word_explorer_start():
    """Start a word-explorer challenge."""
    ensure_engine()
    challenge = _generate_word_explorer_challenge()
    if not challenge:
        return jsonify({'ok': False, 'message': 'No data'})
    cid = f"we:{int(time.time()*1000)}:{random.randint(1000,9999)}"
    valid_words = challenge.pop('valid_words')
    challenge['id'] = cid
    app._game_cache[cid] = {'valid_words': valid_words, 'created': time.time()}
    return jsonify({'ok': True, 'challenge': challenge})


@app.route('/api/game/word-explorer/guess', methods=['POST'])
def word_explorer_guess():
    """Check a single guessed word in word-explorer."""
    data = request.get_json(silent=True) or {}
    cid = data.get('id')
    guess = data.get('guess', '').strip()
    if cid not in app._game_cache:
        return jsonify({'ok': False, 'message': 'Session expired'})
    valid = app._game_cache[cid].get('valid_words', [])
    found = guess in valid
    return jsonify({'ok': True, 'found': found, 'word': guess})


@app.route('/api/game/word-explorer/finish', methods=['POST'])
def word_explorer_finish():
    """Finish word-explorer and score."""
    data = request.get_json(silent=True) or {}
    cid = data.get('id')
    found_words = data.get('found_words', [])
    player = data.get('player', '').strip()
    entry = app._game_cache.pop(cid, None)
    if not entry:
        return jsonify({'ok': False, 'message': 'Session expired'})
    valid = entry.get('valid_words', [])
    correct = [w for w in found_words if w in valid]
    total_points = len(correct) * 15
    all_found = len(correct) == len(valid) and len(valid) > 0

    session = _get_session(player) if player else None
    new_achievements = []
    if session:
        session['modes_played'].add('word-explorer')
        session['total_correct'] += len(correct)
        _add_xp(session, total_points)
        new_achievements = _check_achievements(session, {
            'mode': 'word-explorer', 'explorer_complete': all_found,
        })

    _record_leaderboard(player, total_points, mode='word-explorer',
                        correct=len(correct), total=len(valid))

    result = {
        'ok': True, 'total_points': total_points,
        'correct': len(correct), 'total': len(valid),
        'missed': [w for w in valid if w not in found_words],
    }
    if session:
        result['xp'] = session['xp']
        result['player_level'] = session['level']
        if new_achievements:
            result['new_achievements'] = new_achievements
    return jsonify(result)


# ── Pattern Master endpoints ─────────────────────────────────────────

@app.route('/api/game/pattern-master/start')
def pattern_master_start():
    """Start a pattern-master challenge."""
    ensure_engine()
    challenge = _generate_pattern_master_challenge()
    if not challenge:
        return jsonify({'ok': False, 'message': 'Not enough data'})
    cid = f"pm:{int(time.time()*1000)}:{random.randint(1000,9999)}"
    answer_map = challenge.pop('answer_map')
    challenge['id'] = cid
    app._game_cache[cid] = {'answer_map': answer_map, 'created': time.time()}
    return jsonify({'ok': True, 'challenge': challenge})


@app.route('/api/game/pattern-master/submit', methods=['POST'])
def pattern_master_submit():
    """Submit pattern-master answers: {id, matches: {word: scheme}}."""
    data = request.get_json(silent=True) or {}
    cid = data.get('id')
    matches = data.get('matches', {})
    player = data.get('player', '').strip()
    entry = app._game_cache.pop(cid, None)
    if not entry:
        return jsonify({'ok': False, 'message': 'Session expired'})
    answer_map = entry.get('answer_map', {})
    correct = sum(1 for w, s in matches.items() if answer_map.get(w) == s)
    total = len(answer_map)
    perfect = correct == total and total > 0
    total_points = correct * 25

    session = _get_session(player) if player else None
    new_achievements = []
    if session:
        session['modes_played'].add('pattern-master')
        session['total_correct'] += correct
        _add_xp(session, total_points)
        new_achievements = _check_achievements(session, {
            'mode': 'pattern-master', 'pattern_perfect': perfect,
        })

    _record_leaderboard(player, total_points, mode='pattern-master',
                        correct=correct, total=total)

    result = {
        'ok': True, 'total_points': total_points,
        'correct': correct, 'total': total,
        'correct_answers': answer_map,
    }
    if session:
        result['xp'] = session['xp']
        result['player_level'] = session['level']
        if new_achievements:
            result['new_achievements'] = new_achievements
    return jsonify(result)


# ── Root Chain endpoints ─────────────────────────────────────────────

@app.route('/api/game/root-chain/start')
def root_chain_start():
    """Start a root-chain challenge."""
    ensure_engine()
    challenge = _generate_root_chain_challenge()
    if not challenge:
        return jsonify({'ok': False, 'message': 'Not enough data'})
    cid = f"rc:{int(time.time()*1000)}:{random.randint(1000,9999)}"
    chain = challenge.pop('chain')
    challenge['id'] = cid
    # send steps without answers
    steps_out = []
    answers = []
    for step in chain:
        ans = step.pop('answer')
        answers.append(ans)
        steps_out.append(step)
    challenge['steps'] = steps_out
    app._game_cache[cid] = {'answers': answers, 'created': time.time()}
    return jsonify({'ok': True, 'challenge': challenge})


@app.route('/api/game/root-chain/submit', methods=['POST'])
def root_chain_submit():
    """Submit root-chain answers: {id, answers: [str]}."""
    data = request.get_json(silent=True) or {}
    cid = data.get('id')
    user_answers = data.get('answers', [])
    player = data.get('player', '').strip()
    entry = app._game_cache.pop(cid, None)
    if not entry:
        return jsonify({'ok': False, 'message': 'Session expired'})
    correct_answers = entry.get('answers', [])
    correct = 0
    results = []
    for i, (ua, ca) in enumerate(zip(user_answers, correct_answers)):
        is_correct = ua.strip() == ca
        correct += int(is_correct)
        results.append({'step': i+1, 'correct': is_correct, 'answer': ca})
    total = len(correct_answers)
    all_correct = correct == total and total > 0
    total_points = correct * 30

    session = _get_session(player) if player else None
    new_achievements = []
    if session:
        session['modes_played'].add('root-chain')
        session['total_correct'] += correct
        _add_xp(session, total_points)
        new_achievements = _check_achievements(session, {
            'mode': 'root-chain', 'chain_complete': all_correct,
        })

    _record_leaderboard(player, total_points, mode='root-chain',
                        correct=correct, total=total)

    result_data = {
        'ok': True, 'total_points': total_points,
        'correct': correct, 'total': total,
        'results': results,
    }
    if session:
        result_data['xp'] = session['xp']
        result_data['player_level'] = session['level']
        if new_achievements:
            result_data['new_achievements'] = new_achievements
    return jsonify(result_data)


# ── Player session endpoint ──────────────────────────────────────────

@app.route('/api/game/session')
def game_session():
    """Get current player session data."""
    player = request.args.get('player', '').strip()
    if not player:
        return jsonify({'ok': False, 'message': 'No player name'})
    session = _get_session(player)
    return jsonify({
        'ok': True,
        'xp': session['xp'],
        'level': session['level'],
        'streak': session['streak'],
        'best_streak': session['best_streak'],
        'total_correct': session['total_correct'],
        'total_wrong': session['total_wrong'],
        'achievements': [ACHIEVEMENTS[a] for a in session['achievements'] if a in ACHIEVEMENTS],
        'modes_played': list(session['modes_played']),
    })


@app.route('/api/game/achievements')
def game_achievements():
    """Get all available achievements and player progress."""
    player = request.args.get('player', '').strip()
    session = _get_session(player) if player else None
    all_ach = []
    for key, ach in ACHIEVEMENTS.items():
        entry = {**ach, 'id': key}
        if session:
            entry['unlocked'] = key in session['achievements']
        all_ach.append(entry)
    return jsonify({'ok': True, 'achievements': all_ach})

if __name__ == '__main__':
    print("Initializing data...")
    n_roots, n_schemes = init_data()
    print(f"✓ Loaded {n_roots} roots and {n_schemes} schemes")
    print("\nStarting web server on http://localhost:5000")
    print("Open your browser and navigate to http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    app.run(debug=False, host='127.0.0.1', port=5000)
