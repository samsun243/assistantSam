"""
Window Plugin.
Handles advanced window management, virtual desktops, and window positioning.
"""

import os
import subprocess
from .base_plugin import BasePlugin


class WindowPlugin(BasePlugin):
    """Plugin for window management."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def get_commands(self):
        """Get window commands."""
        return {
            "fenêtre suivante": "NEXT_WINDOW",
            "fenêtre précédente": "PREVIOUS_WINDOW",
            "bureau suivant": "NEXT_DESKTOP",
            "bureau précédent": "PREVIOUS_DESKTOP",
            "va au bureau *": "GOTO_DESKTOP",
            "fenêtre à gauche": "WINDOW_LEFT",
            "fenêtre à droite": "WINDOW_RIGHT",
            "fenêtre en haut": "WINDOW_TOP",
            "fenêtre en bas": "WINDOW_BOTTOM",
            "plein écran": "FULLSCREEN",
            "maximise": "MAXIMIZE",
            "restaure": "RESTORE",
            # "va sur *": "SWITCH_TO_APP", # Requires advanced app switching logic not yet in PlatformManager
            # "active *": "SWITCH_TO_APP",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute window command using PlatformManager."""
        try:
            if action == "NEXT_WINDOW":
                self.platform.switch_window(reverse=False)
                return True
            
            elif action == "PREVIOUS_WINDOW":
                self.platform.switch_window(reverse=True)
                return True
            
            elif action == "NEXT_DESKTOP":
                self.platform.switch_desktop(1)
                return True
            
            elif action == "PREVIOUS_DESKTOP":
                self.platform.switch_desktop(-1)
                return True
            
            elif action == "GOTO_DESKTOP":
                desktop_num = self._extract_number(arg)
                if desktop_num > 0:
                    self.platform.goto_desktop(desktop_num - 1)
                    return True
                return False
            
            elif action == "WINDOW_LEFT":
                self.platform.move_window("left")
                return True
            
            elif action == "WINDOW_RIGHT":
                self.platform.move_window("right")
                return True
            
            elif action == "WINDOW_TOP":
                self.platform.move_window("top")
                return True
            
            elif action == "WINDOW_BOTTOM":
                self.platform.move_window("bottom")
                return True
            
            elif action == "FULLSCREEN":
                self.platform.toggle_fullscreen()
                return True
            
            elif action == "MAXIMIZE":
                self.platform.maximize_window()
                return True
            
            elif action == "RESTORE":
                # Restore often same as maximize or requires specific logic
                self.platform.maximize_window() 
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Window plugin error: {e}")
            return False
    
    def _extract_number(self, text: str) -> int:
        """Extract number from text."""
        import re
        match = re.search(r'\d+', text)
        if match:
            return int(match.group())
        return 0
    
    def get_help(self):
        """Get help for window plugin."""
        return """
Plugin Fenêtres - Commandes disponibles:
  • fenêtre suivante/précédente - Navigation fenêtres
  • bureau suivant/précédent - Navigation bureaux
  • va au bureau [N] - Bureau spécifique
  • fenêtre à gauche/droite/haut/bas - Position fenêtre
  • plein écran - Toggle plein écran
  • maximise/restaure - Maximiser/restaurer
  • va sur [app] - Activer application
"""
