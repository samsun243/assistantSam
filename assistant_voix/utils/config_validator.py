"""Configuration validator and simple inference helpers.

Provides functions to validate `config/commandes.json` entries against
security rules and a small heuristic to infer a command when a phrase
is not present in the configuration.
"""
from typing import Dict, Tuple, List, Optional
import difflib
import shutil


def validate_commands(commands: Dict[str, str], security_config: Dict) -> Tuple[bool, List[str]]:
    """Validate command templates and actions.

    Returns (is_valid, issues)
    """
    issues: List[str] = []
    whitelist = security_config.get('whitelist', []) or []
    blacklist = security_config.get('blacklist', []) or []
    max_len = security_config.get('max_command_length', 1000)

    for template, action in commands.items():
        if not isinstance(template, str) or not isinstance(action, str):
            issues.append(f"Invalid types for template/action: {template!r} -> {action!r}")
            continue

        # If template contains wildcard but action doesn't accept an argument, warn
        if '*' in template and '{0}' not in action:
            issues.append(f"Template contains '*' but action has no '{'{0}'}' placeholder: {template} -> {action}")

        # Blacklist check
        low = (template + ' ' + action).lower()
        for b in blacklist:
            if b and b.lower() in low:
                issues.append(f"Blacklisted substring '{b}' found in {template} -> {action}")

        # Max length
        if len(action) > max_len:
            issues.append(f"Action too long for {template} (len={len(action)})")

    is_valid = len(issues) == 0
    return is_valid, issues


def infer_command(phrase: str, commands: Dict[str, str]) -> Optional[Tuple[str, str]]:
    """Try to infer a likely command for a free-form phrase.

    This uses only simple heuristics (keyword matching, fuzzy lookup, etc.).
    It does **not** invoke any AI/language model; callers such as
    :class:`core.command_executor.CommandExecutor` may optionally call an
    AI fallback later if the heuristic returns ``None`` and the configuration
    enables it.

    Returns (template, action) suggestion or None.
    """
    phrase = phrase.lower().strip()

    # 1) Exact substring match on known words (common apps)
    app_map = {
        'spotify': 'xdg-open https://open.spotify.com',
        'firefox': 'firefox &',
        'chrome': 'google-chrome &',
        'code': 'code &',
        'vlc': 'vlc &',
    }
    for k, cmd in app_map.items():
        if k in phrase:
            return (f"ouvre {k}", cmd)

    # 2) If phrase starts with 'ouvre' attempt to open using xdg-open the rest
    if phrase.startswith('ouvre '):
        target = phrase[len('ouvre '):].strip()
        # if it looks like a url add scheme
        if target.startswith('http') or '.' in target:
            return (f"ouvre {target}", f"xdg-open {target} &")
        # else try executable
        if shutil.which(target):
            return (f"ouvre {target}", f"{target} &")
        # fallback to xdg-open search
        return (f"ouvre {target}", f"xdg-open https://www.google.com/search?q={target} &")

    # 3) Fuzzy match against existing templates
    templates = list(commands.keys())
    if templates:
        matches = difflib.get_close_matches(phrase, templates, n=1, cutoff=0.6)
        if matches:
            t = matches[0]
            return (t, commands[t])

    return None
