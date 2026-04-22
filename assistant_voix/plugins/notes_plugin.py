"""
Notes Plugin.
Manages personal notes.
"""

import json
from pathlib import Path
from .base_plugin import BasePlugin

class NotesPlugin(BasePlugin):
    """Plugin for keeping notes."""

    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback)
        self.notes_file = Path("data/notes.json")
        self.notes_file.parent.mkdir(parents=True, exist_ok=True)
        self.notes = self._load_notes()

    def get_commands(self):
        return {
            "note *": "ADD_NOTE",
            "prend note de *": "ADD_NOTE",
            "lis mes notes": "READ_NOTES",
            "quelles sont mes notes": "READ_NOTES",
            "efface mes notes": "CLEAR_NOTES"
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "ADD_NOTE":
            return self._add_note(arg)
        elif action == "READ_NOTES":
            return self._read_notes()
        elif action == "CLEAR_NOTES":
            return self._clear_notes()
        return False

    def _load_notes(self):
        if self.notes_file.exists():
            try:
                with open(self.notes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_notes(self):
        with open(self.notes_file, 'w', encoding='utf-8') as f:
            json.dump(self.notes, f, indent=2, ensure_ascii=False)
        
        # Emit to web UI
        try:
            from web.app import socketio
            socketio.emit('notes_update', {'notes': self.notes})
        except:
            pass

    def _add_note(self, text: str) -> bool:
        if not text: return False
        self.notes.append(text)
        self._save_notes()
        msg = f"Note enregistrée : {text}"
        print(f"📝 {msg}")
        self.speak("C'est noté.")
        return True

    def _read_notes(self) -> bool:
        if not self.notes:
            self.speak("Tu n'as aucune note.")
            return True
        
        msg = "Voici tes notes : " + ". ".join(self.notes)
        self.speak(msg)
        return True

    def _clear_notes(self) -> bool:
        self.notes = []
        self._save_notes()
        self.speak("J'ai effacé toutes tes notes.")
        return True

    def get_help(self):
        return "Plugin Notes: note [texte], lis mes notes, efface mes notes"
