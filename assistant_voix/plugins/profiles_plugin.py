"""
Profiles Plugin: manage user profiles and custom commands per profile.
Stores profiles in `data/profiles.json`.
"""

import json
import os
from .base_plugin import BasePlugin


class ProfilesPlugin(BasePlugin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.path = 'data/profiles.json'
        self.profiles = self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.profiles, f, indent=2, ensure_ascii=False)

    def get_commands(self):
        # no direct voice commands; management via automation or UI
        return {}

    def create_profile(self, name: str, commands: dict):
        self.profiles[name] = commands
        self._save()

    def delete_profile(self, name: str):
        if name in self.profiles:
            del self.profiles[name]
            self._save()

    def list_profiles(self):
        return list(self.profiles.keys())

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute a command defined in any profile.
        The profiles store a mapping of spoken phrase -> shell command.
        """
        try:
            for profile_name, commands in self.profiles.items():
                if not isinstance(commands, dict):
                    continue
                if phrase in commands:
                    cmd = commands[phrase]
                    try:
                        import subprocess
                        subprocess.Popen(cmd, shell=True)
                        return True
                    except Exception:
                        return False
        except Exception:
            return False

        return False

    def get_help(self):
        return """
Plugin Profils: gérer profils utilisateurs et commandes personnalisées.
Utilisez l'API Web pour créer/supprimer liaisons.
"""
