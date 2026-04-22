"""
File Manager Plugin.
Handles directory listing, file search, and opening files.
"""

import os
import subprocess
import platform
from pathlib import Path
from .base_plugin import BasePlugin

class FileManagerPlugin(BasePlugin):
    """Plugin to manage and explore files."""
    
    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback=tts_callback)
        self.current_path = str(Path.home())
        from core.platform_manager import PlatformManager
        self.platform = PlatformManager()

    def list_directory(self, path=None):
        """Lists files and folders in a directory."""
        target = path or self.current_path
        if not os.path.exists(target):
            return {"error": "Path doesn't exist"}
            
        try:
            items = []
            for item in os.listdir(target):
                full_path = os.path.join(target, item)
                is_dir = os.path.isdir(full_path)
                items.append({
                    "name": item,
                    "path": full_path,
                    "is_dir": is_dir,
                    "size": os.path.getsize(full_path) if not is_dir else 0
                })
            # Sort: Directories first, then alphabetically
            items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
            return {"path": target, "items": items}
        except Exception as e:
            return {"error": str(e)}

    def open_file(self, path):
        """Opens a file or folder using the system default application."""
        try:
            if self.platform.is_windows:
                os.startfile(path)
            elif self.platform.is_mac:
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
            return {"status": "success"}
        except Exception as e:
            return {"error": str(e)}

    def search_files(self, query, root_path=None):
        """Simple search for files matching a query."""
        root = root_path or self.current_path
        matches = []
        try:
            for dirpath, dirnames, filenames in os.walk(root):
                # Max 50 results
                if len(matches) > 50: break
                
                for name in dirnames + filenames:
                    if query.lower() in name.lower():
                        matches.append({
                            "name": name,
                            "path": os.path.join(dirpath, name),
                            "is_dir": os.path.isdir(os.path.join(dirpath, name))
                        })
            return matches
        except Exception as e:
            return {"error": str(e)}

    def get_commands(self):
        """File management voice commands."""
        return {
            "ouvre mon dossier personnel": "OPEN_HOME",
            "ouvre le dossier downloads": "OPEN_DOWNLOADS",
            "cherche le fichier": "SEARCH_FILE"
        }

    def execute(self, phrase, action, arg=""):
        """Execute a file management command."""
        if action == "OPEN_HOME":
            self.open_file(str(Path.home()))
            self.speak("J'ouvre votre dossier personnel.")
            return True
        elif action == "OPEN_DOWNLOADS":
            downloads = str(Path.home() / "Downloads")
            if os.path.exists(downloads):
                self.open_file(downloads)
                self.speak("J'ouvre votre dossier de téléchargements.")
                return True
            else:
                self.speak("Le dossier téléchargements est introuvable.")
                return False
        elif action == "SEARCH_FILE":
            self.speak(f"Recherche de {arg} en cours...")
            results = self.search_files(arg)
            if results:
                self.speak(f"J'ai trouvé {len(results)} fichiers correspondants.")
                return True
            else:
                self.speak("Aucun fichier trouvé.")
                return False
        return False
