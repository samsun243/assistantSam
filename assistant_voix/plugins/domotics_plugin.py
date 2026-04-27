"""
Domotics Plugin.
Extracted from Jarvis.
Controls Home Assistant via its REST API (lights, plugs, scenes).
"""

import os
import requests
from .base_plugin import BasePlugin

class DomoticsPlugin(BasePlugin):
    """Plugin to control Home Assistant devices."""
    
    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback=tts_callback)
        self.ha_url = os.getenv("HA_URL")
        self.ha_token = os.getenv("HA_TOKEN")
        self.headers = {
            "Authorization": f"Bearer {self.ha_token}",
            "Content-Type": "application/json"
        }

    def get_commands(self):
        return {
            "allume la lumière": "HA_LIGHT",
            "éteins la lumière": "HA_LIGHT",
            "allume la prise": "HA_PLUG",
            "éteins la prise": "HA_PLUG",
            "active la scène": "HA_SCENE"
        }

    def execute(self, phrase: str, action: str, arg: str = '') -> bool:
        if not self.ha_url or not self.ha_token:
            print("[DOMOTICS] Home Assistant non configuré (HA_URL/HA_TOKEN manquants).")
            # We don't speak here to avoid spamming the user if they don't have HA.
            return False

        try:
            if action == "HA_LIGHT":
                # Very basic mapping. The brain (LLM) should ideally pass JSON,
                # but here we use simple text mapping as a fallback.
                entity_id = "light.salon" if "salon" in phrase.lower() else "light.bureau"
                service = "turn_on" if "allume" in phrase.lower() else "turn_off"
                url = f"{self.ha_url}/api/services/light/{service}"
                requests.post(url, headers=self.headers, json={"entity_id": entity_id}, timeout=5)
                self.speak(f"Lumière {'allumée' if service == 'turn_on' else 'éteinte'}.")
                return True
                
            if action == "HA_PLUG":
                entity_id = "switch.prise"
                service = "turn_on" if "allume" in phrase.lower() else "turn_off"
                url = f"{self.ha_url}/api/services/switch/{service}"
                requests.post(url, headers=self.headers, json={"entity_id": entity_id}, timeout=5)
                self.speak(f"Prise {'activée' if service == 'turn_on' else 'désactivée'}.")
                return True
                
            if action == "HA_SCENE":
                scene_id = f"scene.{arg}" if arg else "scene.cinema"
                url = f"{self.ha_url}/api/services/scene/turn_on"
                requests.post(url, headers=self.headers, json={"entity_id": scene_id}, timeout=5)
                self.speak("Scène activée.")
                return True

        except Exception as e:
            print(f"[DOMOTICS] Erreur API HA : {e}")
            self.speak("Désolé, je n'ai pas pu contacter la maison.")
            return False

        return False
