from utils.config_validator import validate_commands, infer_command


def test_validate_commands_warns_on_wildcard_without_placeholder():
    cmds = {"ouvre *": "xdg-open https://example.com"}
    sec = {"blacklist": [], "whitelist": [], "max_command_length": 200}
    valid, issues = validate_commands(cmds, sec)
    assert not valid
    assert any("'{'" in i or "placeholder" in i for i in issues)


def test_infer_command_opens_spotify():
    cmds = {}
    suggestion = infer_command("ouvre spotify", cmds)
    assert suggestion is not None
    templ, action = suggestion
    assert "spotify" in templ
    assert "spotify" in action or "open.spotify" in action


def test_config_manager_defaults(tmp_path):
    from core.config_manager import ConfigManager
    # create a fresh config dir to avoid any pre-existing values
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir()
    cm = ConfigManager(config_dir=str(cfg_dir))
    # new security keys should exist with their default values
    assert cm.get('security.use_ai_fallback') is False
    assert cm.get('security.ai_model') == 'google/flan-t5-small'
