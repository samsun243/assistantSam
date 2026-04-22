"""
Text Editor Plugin.
Handles voice-controlled text editing including dictation, formatting, and manipulation.
"""

import subprocess
import re
from .base_plugin import BasePlugin


class TextEditorPlugin(BasePlugin):
    """Plugin for text editing via voice commands."""
    
    # Punctuation mapping
    PUNCTUATION = {
        "point": ".",
        "virgule": ",",
        "point virgule": ";",
        "point d'interrogation": "?",
        "point d'exclamation": "!",
        "deux points": ":",
        "guillemets": '"',
        "apostrophe": "'",
        "parenthèse ouvrante": "(",
        "parenthèse fermante": ")",
        "crochet ouvrant": "[",
        "crochet fermant": "]",
        "accolade ouvrante": "{",
        "accolade fermante": "}",
        "tiret": "-",
        "underscore": "_",
        "slash": "/",
        "backslash": "\\",
        "arobase": "@",
        "dièse": "#",
        "dollar": "$",
        "pourcent": "%",
        "et commercial": "&",
        "astérisque": "*",
        "plus": "+",
        "égal": "=",
    }
    
    def get_commands(self):
        """Get text editing commands."""
        commands = {
            # Dictation
            "écris *": "TYPE_TEXT",
            "tape *": "TYPE_TEXT",
            "nouvelle ligne": "NEW_LINE",
            "nouveau paragraphe": "NEW_PARAGRAPH",
            "espace": "SPACE",
            "tabulation": "TAB",
            
            # Deletion
            "efface": "DELETE",
            "supprime": "DELETE",
            "efface le mot": "DELETE_WORD",
            "supprime le mot": "DELETE_WORD",
            "efface la ligne": "DELETE_LINE",
            "supprime la ligne": "DELETE_LINE",
            "efface tout": "DELETE_ALL",
            "supprime tout": "DELETE_ALL",
            
            # Selection
            "sélectionne le mot": "SELECT_WORD",
            "sélectionne la ligne": "SELECT_LINE",
            "sélectionne tout": "SELECT_ALL",
            "sélectionne * mots": "SELECT_N_WORDS",
            
            # Navigation
            "début de ligne": "LINE_START",
            "fin de ligne": "LINE_END",
            "mot suivant": "NEXT_WORD",
            "mot précédent": "PREV_WORD",
            "ligne suivante": "NEXT_LINE",
            "ligne précédente": "PREV_LINE",
            "début du document": "DOC_START",
            "fin du document": "DOC_END",
            
            # Formatting
            "majuscule": "UPPERCASE",
            "minuscule": "LOWERCASE",
            "capitalise": "CAPITALIZE",
            "gras": "BOLD",
            "italique": "ITALIC",
            "souligne": "UNDERLINE",
            
            # Correction
            "annule": "UNDO",
            "refais": "REDO",
            "remplace * par *": "REPLACE",
            
            # Special commands
            "sauvegarde": "SAVE",
            "cherche *": "FIND",
        }
        
        # Add punctuation commands
        for word, char in self.PUNCTUATION.items():
            commands[word] = f"PUNCT:{char}"
        
        return commands
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute text editing command."""
        try:
            # Dictation
            if action == "TYPE_TEXT":
                return self._type_text(arg)
            
            elif action == "NEW_LINE":
                return self._press_key("Return")
            
            elif action == "NEW_PARAGRAPH":
                return self._press_key("Return Return")
            
            elif action == "SPACE":
                return self._type_text(" ")
            
            elif action == "TAB":
                return self._press_key("Tab")
            
            # Deletion
            elif action == "DELETE":
                return self._press_key("BackSpace")
            
            elif action == "DELETE_WORD":
                return self._press_key("ctrl+BackSpace")
            
            elif action == "DELETE_LINE":
                return self._press_key("Home shift+End BackSpace")
            
            elif action == "DELETE_ALL":
                return self._press_key("ctrl+a BackSpace")
            
            # Selection
            elif action == "SELECT_WORD":
                return self._press_key("ctrl+shift+Right")
            
            elif action == "SELECT_LINE":
                return self._press_key("Home shift+End")
            
            elif action == "SELECT_ALL":
                return self._press_key("ctrl+a")
            
            elif action == "SELECT_N_WORDS":
                n = self._extract_number(arg)
                if n > 0:
                    keys = " ".join(["ctrl+shift+Right"] * n)
                    return self._press_key(keys)
                return False
            
            # Navigation
            elif action == "LINE_START":
                return self._press_key("Home")
            
            elif action == "LINE_END":
                return self._press_key("End")
            
            elif action == "NEXT_WORD":
                return self._press_key("ctrl+Right")
            
            elif action == "PREV_WORD":
                return self._press_key("ctrl+Left")
            
            elif action == "NEXT_LINE":
                return self._press_key("Down")
            
            elif action == "PREV_LINE":
                return self._press_key("Up")
            
            elif action == "DOC_START":
                return self._press_key("ctrl+Home")
            
            elif action == "DOC_END":
                return self._press_key("ctrl+End")
            
            # Formatting
            elif action == "UPPERCASE":
                return self._format_text(str.upper)
            
            elif action == "LOWERCASE":
                return self._format_text(str.lower)
            
            elif action == "CAPITALIZE":
                return self._format_text(str.capitalize)
            
            elif action == "BOLD":
                return self._press_key("ctrl+b")
            
            elif action == "ITALIC":
                return self._press_key("ctrl+i")
            
            elif action == "UNDERLINE":
                return self._press_key("ctrl+u")
            
            # Correction
            elif action == "UNDO":
                return self._press_key("ctrl+z")
            
            elif action == "REDO":
                return self._press_key("ctrl+y")
            
            elif action == "REPLACE":
                return self._replace_text(arg)
            
            # Special
            elif action == "SAVE":
                return self._press_key("ctrl+s")
            
            elif action == "FIND":
                if self._press_key("ctrl+f"):
                    # Wait a bit for find dialog
                    import time
                    time.sleep(0.3)
                    return self._type_text(arg)
                return False
            
            # Punctuation
            elif action.startswith("PUNCT:"):
                char = action.split(":", 1)[1]
                return self._type_text(char)
            
            return False
            
        except Exception as e:
            print(f"❌ Text editor plugin error: {e}")
            return False
    
    def _type_text(self, text: str) -> bool:
        """Type text using xdotool."""
        try:
            subprocess.run(
                ["xdotool", "type", "--", text],
                check=True,
                timeout=5
            )
            print(f"✍️  Texte tapé: {text}")
            return True
        except Exception as e:
            print(f"❌ Erreur frappe: {e}")
            return False
    
    def _press_key(self, keys: str) -> bool:
        """Press keyboard keys using xdotool."""
        try:
            subprocess.run(
                ["xdotool", "key", "--", keys],
                check=True,
                timeout=2
            )
            return True
        except Exception as e:
            print(f"❌ Erreur touche: {e}")
            return False
    
    def _format_text(self, formatter) -> bool:
        """Format selected text."""
        try:
            # Copy current selection
            self._press_key("ctrl+c")
            
            # Wait a bit for clipboard
            import time
            time.sleep(0.1)
            
            # Get clipboard content
            result = subprocess.run(
                ["xclip", "-o", "-selection", "clipboard"],
                capture_output=True,
                text=True,
                timeout=1
            )
            
            if result.returncode == 0 and result.stdout:
                # Format text
                formatted = formatter(result.stdout)
                
                # Type formatted text
                return self._type_text(formatted)
            
            return False
        except Exception as e:
            print(f"❌ Erreur formatage: {e}")
            return False
    
    def _replace_text(self, arg: str) -> bool:
        """Replace text using find and replace."""
        try:
            # Parse "old par new" or "old by new"
            parts = re.split(r'\s+par\s+|\s+by\s+', arg, maxsplit=1)
            if len(parts) != 2:
                print("⚠️  Format: 'remplace [ancien] par [nouveau]'")
                return False
            
            old_text, new_text = parts
            
            # Open find and replace (Ctrl+H in many editors)
            self._press_key("ctrl+h")
            
            import time
            time.sleep(0.3)
            
            # Type old text
            self._type_text(old_text)
            
            # Tab to replacement field
            self._press_key("Tab")
            time.sleep(0.1)
            
            # Type new text
            self._type_text(new_text)
            
            # Press Enter or click Replace All (depends on editor)
            self._press_key("alt+a")  # Replace All in many editors
            
            print(f"🔄 Remplacement: '{old_text}' → '{new_text}'")
            return True
            
        except Exception as e:
            print(f"❌ Erreur remplacement: {e}")
            return False
    
    def _extract_number(self, text: str) -> int:
        """Extract number from text."""
        match = re.search(r'\d+', text)
        if match:
            return int(match.group())
        return 0
    
    def get_help(self):
        """Get help for text editor plugin."""
        return """
Plugin Éditeur de Texte - Commandes disponibles:

Dictée:
  • écris [texte] - Tape du texte
  • nouvelle ligne - Retour à la ligne
  • nouveau paragraphe - Double retour
  • espace / tabulation - Caractères spéciaux

Suppression:
  • efface - Supprime caractère
  • efface le mot - Supprime mot
  • efface la ligne - Supprime ligne
  • efface tout - Supprime tout

Sélection:
  • sélectionne le mot/ligne/tout
  • sélectionne [N] mots

Navigation:
  • début/fin de ligne
  • mot suivant/précédent
  • début/fin du document

Formatage:
  • majuscule/minuscule/capitalise
  • gras/italique/souligne

Ponctuation:
  • point, virgule, point virgule
  • guillemets, parenthèses, etc.

Correction:
  • annule / refais
  • remplace [X] par [Y]

Spécial:
  • sauvegarde
  • cherche [texte]
"""
