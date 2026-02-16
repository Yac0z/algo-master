import pytest

from web_gui import app, init_data
import time


@pytest.fixture(autouse=True)
def client():
    init_data()
    with app.test_client() as client:
        yield client


def _get_answer_from_cache(qid):
    cache = getattr(app, '_game_cache', {})
    return cache.get(qid, {}).get('answer')


# ── Classic quiz tests ────────────────────────────────────────

@pytest.mark.parametrize('level', ['easy', 'medium', 'hard'])
def test_question_levels_and_leaderboard(client, level):
    rv = client.get(f'/api/game/question?level={level}')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip(f'No questions for level {level}')

    q = j['question']
    qid = q['id']
    ans = _get_answer_from_cache(qid)
    if ans is None:
        pytest.skip('Server did not cache answer')

    payload = {'id': qid, 'choice': ans, 'player': 'test-player', 'time': 1.2, 'level': level, 'mode': 'classic'}
    rv2 = client.post('/api/game/validate', json=payload)
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('ok') is True
    assert r2.get('valid') is True
    assert r2.get('points', 0) > 0
    assert 'streak' in r2
    assert 'xp' in r2

    rv3 = client.get('/api/game/leaderboard')
    assert rv3.status_code == 200
    b = rv3.get_json()
    assert b.get('ok') is True
    assert any(e.get('player') == 'test-player' for e in b.get('leaderboard', []))


def test_streak_multiplier(client):
    """Answering multiple questions correctly should build a streak."""
    for i in range(4):
        rv = client.get('/api/game/question?level=easy')
        j = rv.get_json()
        if not j.get('ok'):
            pytest.skip('No questions')
        q = j['question']
        ans = _get_answer_from_cache(q['id'])
        if ans is None:
            pytest.skip('No cached answer')
        rv2 = client.post('/api/game/validate', json={
            'id': q['id'], 'choice': ans, 'player': 'streak-tester',
            'time': 1.0, 'level': 'easy', 'mode': 'classic',
        })
        r2 = rv2.get_json()
        assert r2['valid'] is True
        assert r2['streak'] == i + 1


# ── Time Attack tests ─────────────────────────────────────────

def test_time_attack_flow(client):
    rv = client.get('/api/game/time-attack/start?level=easy&count=5')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('No time-attack questions')
    assert 'questions' in j
    assert j.get('time_limit') == 60
    questions = j['questions']
    assert len(questions) > 0

    # build answers from cache
    answers = []
    cache = getattr(app, '_game_cache', {})
    for q in questions:
        qid = q['id']
        entry = cache.get(qid, {})
        ans = entry.get('answer', '')
        answers.append({'id': qid, 'choice': ans, 'time': 0.5})

    rv2 = client.post('/api/game/time-attack/finish', json={
        'player': 'ta-tester', 'answers': answers, 'level': 'easy',
    })
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('ok') is True
    assert r2.get('correct', 0) > 0
    assert r2.get('total_points', 0) > 0


# ── Word Explorer tests ──────────────────────────────────────

def test_word_explorer_flow(client):
    rv = client.get('/api/game/word-explorer/start')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('No word-explorer data')
    ch = j['challenge']
    cid = ch['id']
    hint = ch.get('hint', '')
    assert ch.get('total', 0) > 0

    # guess the hint (should be valid)
    rv2 = client.post('/api/game/word-explorer/guess', json={'id': cid, 'guess': hint})
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('found') is True

    # finish
    rv3 = client.post('/api/game/word-explorer/finish', json={
        'id': cid, 'found_words': [hint], 'player': 'explorer-tester',
    })
    assert rv3.status_code == 200
    r3 = rv3.get_json()
    assert r3.get('ok') is True
    assert r3.get('correct', 0) >= 1


# ── Pattern Master tests ─────────────────────────────────────

def test_pattern_master_flow(client):
    rv = client.get('/api/game/pattern-master/start')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('Not enough data for pattern master')
    ch = j['challenge']
    cid = ch['id']
    words = ch['words']
    schemes = ch['schemes']

    # get correct answers from cache
    cache = getattr(app, '_game_cache', {})
    entry = cache.get(cid, {})
    answer_map = entry.get('answer_map', {})
    if not answer_map:
        pytest.skip('No answer map cached')

    rv2 = client.post('/api/game/pattern-master/submit', json={
        'id': cid, 'matches': answer_map, 'player': 'pm-tester',
    })
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('ok') is True
    assert r2.get('correct') == r2.get('total')


# ── Root Chain tests ─────────────────────────────────────────

def test_root_chain_flow(client):
    rv = client.get('/api/game/root-chain/start')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('Not enough data for root chain')
    ch = j['challenge']
    cid = ch['id']
    steps = ch['steps']
    assert len(steps) > 0

    # get correct answers from cache
    cache = getattr(app, '_game_cache', {})
    entry = cache.get(cid, {})
    answers = entry.get('answers', [])
    if not answers:
        pytest.skip('No answers cached')

    rv2 = client.post('/api/game/root-chain/submit', json={
        'id': cid, 'answers': answers, 'player': 'rc-tester',
    })
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('ok') is True
    assert r2.get('correct') == r2.get('total')
    assert r2.get('total_points', 0) > 0


# ── Session & Achievements tests ─────────────────────────────

def test_session_endpoint(client):
    # first answer a question to create a session
    rv = client.get('/api/game/question?level=easy')
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('No questions')
    q = j['question']
    ans = _get_answer_from_cache(q['id'])
    if ans is None:
        pytest.skip('No cached answer')
    client.post('/api/game/validate', json={
        'id': q['id'], 'choice': ans, 'player': 'session-tester',
        'time': 1.0, 'level': 'easy', 'mode': 'classic',
    })

    rv2 = client.get('/api/game/session?player=session-tester')
    assert rv2.status_code == 200
    s = rv2.get_json()
    assert s.get('ok') is True
    assert s.get('xp', 0) > 0
    assert s.get('total_correct', 0) >= 1


def test_achievements_endpoint(client):
    rv = client.get('/api/game/achievements?player=test-ach')
    assert rv.status_code == 200
    j = rv.get_json()
    assert j.get('ok') is True
    assert len(j.get('achievements', [])) > 0


# ── Leaderboard filter tests ─────────────────────────────────

def test_leaderboard_mode_filter(client):
    # play one classic game
    rv = client.get('/api/game/question?level=easy')
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('No questions')
    q = j['question']
    ans = _get_answer_from_cache(q['id'])
    if ans is None:
        pytest.skip('No cached answer')
    client.post('/api/game/validate', json={
        'id': q['id'], 'choice': ans, 'player': 'filter-tester',
        'time': 1.0, 'level': 'easy', 'mode': 'classic',
    })

    rv2 = client.get('/api/game/leaderboard?mode=classic')
    assert rv2.status_code == 200
    j2 = rv2.get_json()
    assert j2.get('ok') is True
    for e in j2.get('leaderboard', []):
        assert e.get('mode', 'classic') == 'classic'
