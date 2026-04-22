"""
Media Plugin.
Handles media playback control, volume management, and player control.
"""

import os
import subprocess
from .base_plugin import BasePlugin


class MediaPlugin(BasePlugin):
    """Plugin for media control."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def get_commands(self):
        """Get media commands."""
        return {
            "pause": "PAUSE",
            "pause la musique": "PAUSE",
            "reprends": "PLAY",
            "reprends la musique": "PLAY",
            "play": "PLAY",
            "stop": "STOP",
            "stop la musique": "STOP",
            "piste suivante": "NEXT",
            "suivant": "NEXT",
            "piste précédente": "PREVIOUS",
            "précédent": "PREVIOUS",
            "monte le volume": "VOLUME_UP",
            "augmente le volume": "VOLUME_UP",
            "baisse le volume": "VOLUME_DOWN",
            "diminue le volume": "VOLUME_DOWN",
            "volume à *": "VOLUME_SET",
            "mute": "MUTE",
            "démute": "UNMUTE",
            "coupe le son": "MUTE",
            "active le son": "UNMUTE",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute media command using PlatformManager."""
        try:
            if action == "PAUSE" or action == "PLAY":
                self.platform.media_play_pause()
                return True
            
            elif action == "STOP":
                self.platform.media_stop()
                return True
            
            elif action == "NEXT":
                self.platform.media_next()
                return True
            
            elif action == "PREVIOUS":
                self.platform.media_previous()
                return True
            
            elif action == "VOLUME_UP":
                self.platform.volume_up()
                return True
            
            elif action == "VOLUME_DOWN":
                self.platform.volume_down()
                return True
            
            elif action == "VOLUME_SET":
                volume = self._extract_number(arg)
                if 0 <= volume <= 100:
                    self.platform.set_volume(volume)
                    return True
                return False
            
            elif action == "MUTE" or action == "UNMUTE":
                self.platform.volume_mute()
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Media plugin error: {e}")
            return False
    
    def _extract_number(self, text: str) -> int:
        """Extract number from text."""
        import re
        match = re.search(r'\d+', text)
        if match:
            return int(match.group())
        return 0
    
    def get_help(self):
        """Get help for media plugin."""
        return """
Plugin Média - Commandes disponibles:
  • pause / reprends - Contrôle lecture
  • piste suivante / précédente - Navigation
  • monte/baisse le volume - Ajustement volume
  • volume à [X]% - Volume spécifique
  • mute / démute - Couper/activer le son
"""
