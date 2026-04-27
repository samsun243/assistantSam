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

    # --- JARVIS EXTRACT: FILE SORTING ---
    EXTENSIONS = {
        "Images"   : [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".svg", ".ico", ".heic", ".raw"],
        "Videos"   : [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".mpg", ".mpeg", ".3gp", ".ts"],
        "Musique"  : [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus", ".aiff"],
        "Documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".odt", ".ods", ".odp", ".rtf", ".csv", ".epub"],
        "Archives" : [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"],
        "Code"     : [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".h", ".cs", ".php", ".json", ".xml", ".yaml", ".yml", ".sh", ".ts", ".go", ".rs"],
        "Executables": [".apk", ".deb", ".rpm", ".run", ".bin", ".sh", ".AppImage", ".exe", ".msi"],
    }

    def _trouver_extension(self, ext):
        for categorie, extensions in self.EXTENSIONS.items():
            if ext.lower() in extensions:
                return categorie
        return "Autres"

    def trier_par_type(self, cible):
        import shutil
        import time
        if not cible or not os.path.exists(cible):
            return False, "Dossier invalide."
        deplacements, erreurs = 0, 0
        categories = {}
        for item in os.scandir(cible):
            if not item.is_file():
                continue
            ext = Path(item.name).suffix
            categorie = self._trouver_extension(ext)
            dest_dir = os.path.join(cible, categorie)
            try:
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, item.name)
                if os.path.exists(dest_path):
                    base = Path(item.name).stem
                    dest_path = os.path.join(dest_dir, f"{base}_{int(time.time())}{ext}")
                shutil.move(item.path, dest_path)
                deplacements += 1
                categories[categorie] = categories.get(categorie, 0) + 1
            except Exception as e:
                erreurs += 1
        
        if deplacements > 0:
            resume = ", ".join([f"{v} {k}" for k, v in categories.items()])
            return True, f"J'ai trié {deplacements} fichiers : {resume}."
        return True, "Il n'y avait aucun fichier à trier."

    def trier_par_date(self, cible):
        import shutil
        import time
        from datetime import datetime
        if not cible or not os.path.exists(cible):
            return False, "Dossier invalide."
        deplacements, erreurs = 0, 0
        for item in os.scandir(cible):
            if not item.is_file():
                continue
            try:
                mtime = item.stat().st_mtime
                date = datetime.fromtimestamp(mtime)
                annee = str(date.year)
                mois = date.strftime("%m - %B")
                dest_dir = os.path.join(cible, annee, mois)
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, item.name)
                if os.path.exists(dest_path):
                    base = Path(item.name).stem
                    ext = Path(item.name).suffix
                    dest_path = os.path.join(dest_dir, f"{base}_{int(time.time())}{ext}")
                shutil.move(item.path, dest_path)
                deplacements += 1
            except Exception:
                erreurs += 1
        if deplacements > 0:
            return True, f"J'ai rangé {deplacements} fichiers par date de création."
        return True, "Aucun fichier à trier."

    def get_commands(self):
        """File management voice commands."""
        return {
            "ouvre mon dossier personnel": "OPEN_HOME",
            "ouvre le dossier téléchargements": "OPEN_DOWNLOADS",
            "trie mes téléchargements par type": "SORT_DOWNLOADS_TYPE",
            "trie mes téléchargements par date": "SORT_DOWNLOADS_DATE",
            "trie mon bureau par type": "SORT_DESKTOP_TYPE",
            "cherche le fichier": "SEARCH_FILE"
        }

    def execute(self, phrase, action, arg=""):
        """Execute a file management command."""
        downloads_path = str(Path.home() / "Downloads")
        downloads_fr = str(Path.home() / "Téléchargements")
        dl_path = downloads_fr if os.path.exists(downloads_fr) else downloads_path
        
        desktop_path = str(Path.home() / "Desktop")
        desktop_fr = str(Path.home() / "Bureau")
        dt_path = desktop_fr if os.path.exists(desktop_fr) else desktop_path

        if action == "OPEN_HOME":
            self.open_file(str(Path.home()))
            self.speak("J'ouvre votre dossier personnel.")
            return True
        elif action == "OPEN_DOWNLOADS":
            if os.path.exists(dl_path):
                self.open_file(dl_path)
                self.speak("J'ouvre votre dossier de téléchargements.")
                return True
            else:
                self.speak("Le dossier téléchargements est introuvable.")
                return False
        elif action == "SORT_DOWNLOADS_TYPE":
            if os.path.exists(dl_path):
                self.speak("Je trie vos téléchargements par type, un instant...")
                ok, msg = self.trier_par_type(dl_path)
                self.speak(msg)
                return True
            return False
        elif action == "SORT_DOWNLOADS_DATE":
            if os.path.exists(dl_path):
                self.speak("Je trie vos téléchargements chronologiquement...")
                ok, msg = self.trier_par_date(dl_path)
                self.speak(msg)
                return True
            return False
        elif action == "SORT_DESKTOP_TYPE":
            if os.path.exists(dt_path):
                self.speak("Je range votre bureau par type de fichier...")
                ok, msg = self.trier_par_type(dt_path)
                self.speak(msg)
                return True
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
