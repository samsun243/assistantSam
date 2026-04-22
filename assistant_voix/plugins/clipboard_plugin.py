"""
Clipboard Plugin.
Handles clipboard operations including read, write, and history.
"""

import subprocess
from .base_plugin import BasePlugin


class ClipboardPlugin(BasePlugin):
    """Plugin for clipboard management."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def get_commands(self):
        """Get clipboard commands."""
        return {
            "lis le presse-papiers": "READ_CLIPBOARD",
            "qu'y a-t-il dans le presse-papiers": "READ_CLIPBOARD",
            "copie *": "COPY_TEXT",
            "efface le presse-papiers": "CLEAR_CLIPBOARD",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute clipboard command using PlatformManager."""
        try:
            if action == "READ_CLIPBOARD":
                content = self.platform.read_clipboard()
                if content:
                    print(f"\n📋 Presse-papiers:\n{content}")
                else:
                    print("📋 Presse-papiers vide/inaccessible")
                return True
            
            elif action == "COPY_TEXT":
                if arg:
                    self.platform.write_clipboard(arg)
                    print(f"✅ Copié: {arg}")
                    return True
                return False
            
            elif action == "CLEAR_CLIPBOARD":
                self.platform.clear_clipboard()
                print("🗑️  Presse-papiers effacé")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Clipboard plugin error: {e}")
            return False
    
    def get_help(self):
        """Get help for clipboard plugin."""
        return """
Plugin Presse-papiers - Commandes disponibles:
  • lis le presse-papiers - Affiche contenu
  • copie [texte] - Copie texte
  • efface le presse-papiers - Vide le presse-papiers
"""
