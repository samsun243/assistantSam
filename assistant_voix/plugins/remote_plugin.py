"""
Remote Control Plugin (squelette sécurisé).
Provides a simple token-based check for remote commands. The token can be provided via the environment variable `ASSISTANT_API_TOKEN` or via file `config/api_token.txt`.

This plugin does not open network endpoints itself; it's used by `web.app` or other network handlers to validate incoming remote commands.
"""

import os
from .base_plugin import BasePlugin

class RemotePlugin(BasePlugin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.token = os.environ.get('ASSISTANT_API_TOKEN')
        if not self.token:
            try:
                with open('config/api_token.txt', 'r', encoding='utf-8') as f:
                    self.token = f.read().strip()
            except Exception:
                self.token = None

    def validate_token(self, token: str) -> bool:
        if not self.token:
            return False
        return token == self.token

    def get_help(self):
        return """
Plugin Remote (squelette) : validation token pour commandes distantes.
Set ASSISTANT_API_TOKEN or create config/api_token.txt with a token.
"""
