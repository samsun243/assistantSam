"""
Translation Plugin.
Translates phrases between languages using googletrans.
"""

import re
from googletrans import Translator
from .base_plugin import BasePlugin

class TranslationPlugin(BasePlugin):
    """Plugin for translations."""

    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback)
        self.translator = Translator()

    def get_commands(self):
        return {
            "traduis * en *": "TRANSLATE",
            "comment dit-on * en *": "TRANSLATE",
            "traduction de * en *": "TRANSLATE"
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "TRANSLATE":
            match = re.search(r'(.+)\s+en\s+(.+)', arg)
            if match:
                text = match.group(1).strip()
                dest_lang_name = match.group(2).strip()
                return self._translate(text, dest_lang_name)
            else:
                self.speak("Désolé, je n'ai pas compris ce que je dois traduire.")
                return False
        return False

    def _translate(self, text: str, dest_lang_name: str) -> bool:
        try:
            lang_map = {
                "anglais": "en", "français": "fr", "espagnol": "es",
                "allemand": "de", "italien": "it", "portugais": "pt",
                "russe": "ru", "chinois": "zh-cn", "japonais": "ja"
            }
            dest_lang = lang_map.get(dest_lang_name.lower(), dest_lang_name)
            
            result = self.translator.translate(text, dest=dest_lang)
            translated_text = result.text
            
            msg = f"En {dest_lang_name}, '{text}' se dit : {translated_text}"
            print(f"🌐 Translation: {msg}")
            
            try:
                from web.app import socketio
                socketio.emit('log', {'data': f'🌐 {msg}'})
            except:
                pass
            
            self.speak(msg)
            return True
        except Exception as e:
            print(f"❌ Translation error: {e}")
            self.speak("Erreur lors de la traduction.")
            return False

    def get_help(self):
        return "Plugin Traduction: traduis [texte] en [langue]"
