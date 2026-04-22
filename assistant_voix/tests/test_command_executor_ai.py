import pytest

from core.command_executor import CommandExecutor
from core.config_manager import ConfigManager


def test_ai_fallback_triggers_confirmation(monkeypatch):
    # prepare executor with no commands
    cm = ConfigManager()
    cm.set('security.use_ai_fallback', True)
    cm.set('security.auto_execute_inferred_commands', False)
    execu = CommandExecutor({}, cm)

    # make sure heuristic returns None
    monkeypatch.setattr('utils.config_validator.infer_command', lambda phrase, cmds: None)
    # fake AI suggestion
    monkeypatch.setattr('utils.ai_fallback.suggest_command', lambda phrase, cmds, model: ('ouvre test', 'echo test'))

    # executing any phrase should now start confirmation flow
    assert execu.execute('quelque chose') is True
    assert execu.waiting_for_confirmation
    assert execu.pending_command is not None
    # confirm the command
    assert execu.execute('oui') is True
    # history should contain the executed action
    assert any('echo test' in h['command'] for h in execu.history)


def test_ai_fallback_auto_execute(monkeypatch):
    cm = ConfigManager()
    cm.set('security.use_ai_fallback', True)
    cm.set('security.auto_execute_inferred_commands', True)
    execu = CommandExecutor({}, cm)

    monkeypatch.setattr('utils.config_validator.infer_command', lambda p, c: None)
    monkeypatch.setattr('utils.ai_fallback.suggest_command', lambda p, c, m: ('ouvre toto', 'echo toto'))

    assert execu.execute('un truc') is True
    # check history entry marked inferred
    assert execu.history
    assert execu.history[-1].get('inferred')
    assert 'echo toto' in execu.history[-1]['command']


def test_ai_availability_flag():
    from utils.ai_fallback import is_available
    # in CI environment transformers is probably missing, expect False
    assert is_available('google/flan-t5-small') is False
