import pytest

from web_gui import app, init_data


@pytest.fixture(autouse=True)
def client():
    # Ensure data is loaded
    init_data()
    with app.test_client() as client:
        yield client


def test_game_question_and_validate(client):
    rv = client.get('/api/game/question?level=easy')
    assert rv.status_code == 200
    j = rv.get_json()
    if not j.get('ok'):
        pytest.skip('No game questions available in data')

    q = j['question']
    assert 'root' in q and 'choices' in q
    assert 'id' in q

    # look up the correct answer from the server cache
    qid = q['id']
    correct = app._game_cache.get(qid, {}).get('answer')
    assert correct is not None, 'Answer not found in game cache'
    assert correct in q['choices'], 'Correct answer must be among choices'

    rv2 = client.post('/api/game/validate', json={'id': qid, 'choice': correct})
    assert rv2.status_code == 200
    r2 = rv2.get_json()
    assert r2.get('ok') is True
    assert r2.get('valid') is True
