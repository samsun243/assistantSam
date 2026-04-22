"""
Weather Plugin.
Fetches weather information for a specified or default location.
"""

import requests
from .base_plugin import BasePlugin

class WeatherPlugin(BasePlugin):
    """Plugin for checking weather."""

    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback)
        self.default_city = self.config.get('plugins.weather.default_city', 'Paris')

    def get_commands(self):
        return {
            "météo": "GET_WEATHER_DEFAULT",
            "météo à *": "GET_WEATHER_CITY",
            "quel temps fait-il à *": "GET_WEATHER_CITY",
            "prévisions à *": "GET_FORECAST_CITY"
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        city = arg if arg else self.default_city
        
        if action in ["GET_WEATHER_DEFAULT", "GET_WEATHER_CITY"]:
            return self._get_weather(city)
        elif action == "GET_FORECAST_CITY":
            return self._get_weather(city, forecast=True)
            
        return False

    def _get_weather(self, city: str, forecast: bool = False) -> bool:
        try:
            # Using wttr.in for a simple, key-less weather API
            mode = "format=3" if not forecast else "0"
            url = f"https://wttr.in/{city}?{mode}"
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                weather_data = response.text.strip()
                msg = f"La météo pour {weather_data}"
                print(f"🌦️  {msg}")
                
                # Emit to web UI
                try:
                    from web.app import socketio
                    socketio.emit('log', {'data': f'🌦️ {msg}'})
                    socketio.emit('weather_update', {'data': weather_data, 'city': city})
                except:
                    pass
                
                self.speak(msg)
                return True
            else:
                self.speak(f"Désolé, je n'ai pas pu trouver la météo pour {city}.")
                return False
        except Exception as e:
            print(f"❌ Weather plugin error: {e}")
            return False

    def get_help(self):
        return """
Plugin Météo:
  • météo - Météo de votre ville par défaut
  • météo à [ville] - Météo d'une ville précise
"""
