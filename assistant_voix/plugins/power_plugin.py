"""
Power Plugin.
Handles power management, brightness, screen lock, and sleep.
"""

import os
import subprocess
from .base_plugin import BasePlugin


class PowerPlugin(BasePlugin):
    """Plugin for power management."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def get_commands(self):
        """Get power commands."""
        return {
            "augmente la luminosité": "BRIGHTNESS_UP",
            "monte la luminosité": "BRIGHTNESS_UP",
            "baisse la luminosité": "BRIGHTNESS_DOWN",
            "diminue la luminosité": "BRIGHTNESS_DOWN",
            "luminosité à *": "BRIGHTNESS_SET",
            "verrouille l'écran": "LOCK_SCREEN",
            "verrouille": "LOCK_SCREEN",
            "mets en veille": "SUSPEND",
            "suspend": "SUSPEND",
            "hiberne": "HIBERNATE",
            # "éteins l'écran": "SCREEN_OFF", # Not implemented in PlatformManager yet cleanly cross-platform
            # "allume l'écran": "SCREEN_ON",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute power command using PlatformManager."""
        try:
            if action == "BRIGHTNESS_UP":
                self.platform.brightness_up()
                return True
            
            elif action == "BRIGHTNESS_DOWN":
                self.platform.brightness_down()
                return True
            
            elif action == "BRIGHTNESS_SET":
                brightness = self._extract_number(arg)
                if 0 <= brightness <= 100:
                    self.platform.set_brightness(brightness)
                    return True
                return False
            
            elif action == "LOCK_SCREEN":
                self.platform.lock_screen()
                return True
            
            elif action == "SUSPEND":
                self.platform.suspend()
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Power plugin error: {e}")
            return False
    
    def _extract_number(self, text: str) -> int:
        """Extract number from text."""
        import re
        match = re.search(r'\d+', text)
        if match:
            return int(match.group())
        return 0

    
    def get_help(self):
        """Get help for power plugin."""
        return """
Plugin Énergie - Commandes disponibles:
  • augmente/baisse la luminosité - Ajustement luminosité
  • luminosité à [X]% - Luminosité spécifique
  • verrouille l'écran - Verrouillage
  • mets en veille - Suspension
  • éteins/allume l'écran - Contrôle écran
"""
