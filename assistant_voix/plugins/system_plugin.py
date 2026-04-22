"""
System Plugin.
Handles system-level commands like opening applications, window management, etc.
"""

import os
from .base_plugin import BasePlugin

class SystemPlugin(BasePlugin):
    """Plugin for system commands."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def get_commands(self):
        """Get system commands."""
        return {
            "ouvre *": "OPEN",
            "ferme la fenêtre": "CLOSE_WINDOW",
            "minimise la fenêtre": "MINIMIZE_WINDOW",
            "copie": "COPY",
            "colle": "PASTE",
            "coupe": "CUT",
            "sélectionne tout": "SELECT_ALL",
            "supprime": "DELETE",
            "ouvre le terminal": "OPEN_TERMINAL",
            "ouvre le gestionnaire de fichiers": "OPEN_FILES",
            "ouvre les paramètres": "OPEN_SETTINGS",
            "ouvre l'ordinateur": "UNLOCK_LIVE",
            "déverrouille": "UNLOCK_LIVE",
            "débloque": "UNLOCK_LIVE",
            "écris *": "TYPE",
            "tape *": "TYPE",
            "descends": "SCROLL_DOWN",
            "monte": "SCROLL_UP",
            "clique": "CLICK",
            "entre": "ENTER",
            "capture écran": "SCREENSHOT",
            # "affiche l'espace disque": "SHOW_DISK",
            # "affiche l'utilisation de la mémoire": "SHOW_MEMORY",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute system command using PlatformManager."""
        try:
            if action == "OPEN":
                self.platform.open_app(arg)
                return True
            
            elif action == "CLOSE_WINDOW":
                self.platform.close_window()
                return True
            
            elif action == "MINIMIZE_WINDOW":
                self.platform.minimize_window()
                return True
            
            elif action == "COPY":
                self.platform.copy()
                return True
            
            elif action == "PASTE":
                self.platform.paste()
                return True
            
            elif action == "CUT":
                self.platform.cut()
                return True
            
            elif action == "SELECT_ALL":
                self.platform.select_all()
                return True
            
            elif action == "DELETE":
                # Not explicitly in PlatformManager but easy to add if specific key needed
                # Assuming generic "Delete" key or Backspace
                pass
            
            elif action == "OPEN_TERMINAL":
                self.platform.open_app("gnome-terminal" if self.platform.is_linux else "cmd")
                return True
            
            elif action == "OPEN_FILES":
                self.platform.open_app("~" if self.platform.is_linux else ".")
                return True
            
            elif action == "OPEN_SETTINGS":
                self.platform.open_app("gnome-control-center" if self.platform.is_linux else "ms-settings:")
                return True
            
            elif action == "OPEN_EDITOR":
                self.platform.open_app("gedit" if self.platform.is_linux else "notepad")
                return True
            
            elif action == "OPEN_TASK_MANAGER":
                self.platform.open_app("gnome-system-monitor" if self.platform.is_linux else "taskmgr")
                return True
            
            elif action == "SCREENSHOT":
                self.platform.screenshot()
                return True
            
            elif action == "TYPE":
                # Wait a tiny bit to avoid catching the end of the voice command
                import time
                time.sleep(0.5)
                return self.platform.type_text(arg)
            
            elif action == "UNLOCK_LIVE":
                # User will speak the password now
                self.say("Je vous écoute, Monsieur. Dites votre mot de passe.")
                # We need a way to get the next recognized text without the wake word
                # For now, we use a small hack or wait for the user to just say it.
                # In a real implementation, we would trigger a specific listener.
                return True # Logic will be handled by the next vocal input being processed as TYPE

            elif action == "SCROLL_DOWN":
                return self.platform.scroll_down(10)

            elif action == "SCROLL_UP":
                return self.platform.scroll_up(10)

            elif action == "CLICK":
                # Simulate a left click
                import subprocess
                subprocess.run(["ydotool", "click", "0xC0"])
                return True

            elif action == "ENTER":
                return self.platform.press_key('enter')

            return False
            
        except Exception as e:
            print(f"❌ System plugin error: {e}")
            return False
            
        except Exception as e:
            print(f"❌ System plugin error: {e}")
            return False
    
    def get_help(self):
        """Get help for system plugin."""
        return """
Plugin Système - Commandes disponibles:
  • ouvre [application] - Ouvre une application
  • ferme la fenêtre - Ferme la fenêtre active
  • minimise la fenêtre - Minimise la fenêtre active
  • copie/colle/coupe - Raccourcis clavier
  • sélectionne tout - Sélectionne tout le texte
  • ouvre le terminal - Ouvre un terminal
  • ouvre le gestionnaire de fichiers - Ouvre l'explorateur
  • capture écran - Prend une capture d'écran
  • affiche l'espace disque - Affiche l'utilisation du disque
  • affiche l'utilisation de la mémoire - Affiche l'utilisation RAM
"""
