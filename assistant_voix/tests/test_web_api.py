import pytest

from web import app as webapp

@pytest.fixture

def client():
    webapp.assistant_ref = None
    webapp.app.config['TESTING'] = True
    with webapp.app.test_client() as client:
        yield client


def test_security_settings_no_assistant(client):
    # no assistant set, should return 503
    rv = client.get('/api/security/settings')
    assert rv.status_code == 503


def test_security_settings_with_assistant(client):
    # set up minimal assistant
    from main import VoiceAssistant
    assistant = VoiceAssistant()
    assistant.config.set('security.auto_execute_inferred_commands', True)
    webapp.assistant_ref = assistant
    rv = client.get('/api/security/settings')
    assert rv.status_code == 200
    j = rv.get_json()
    assert j.get('auto_execute_inferred_commands') is True
    # new AI flags should exist even if default
    assert 'use_ai_fallback' in j
    assert 'ai_model' in j
    # now try updating them
    res = client.post('/api/security/settings', json={
        'use_ai_fallback': True,
        'ai_model': 'test-model'
    })
    assert res.status_code == 200
    # fetch again to verify the change
    rv2 = client.get('/api/security/settings')
    j2 = rv2.get_json()
    assert j2.get('use_ai_fallback') is True
    assert j2.get('ai_model') == 'test-model'

def test_inferred_history_empty(client):
    rv = client.get('/api/history/inferred')
    assert rv.status_code == 200
    assert rv.get_json() == []
