"""
News Plugin.
Fetches latest news headlines from RSS feeds.
"""

import feedparser
from .base_plugin import BasePlugin

class NewsPlugin(BasePlugin):
    """Plugin for latest news."""

    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback)
        self.rss_url = self.config.get('plugins.news.rss_url', 'https://www.lemonde.fr/rss/une.xml')

    def get_commands(self):
        return {
            "quelles sont les nouvelles": "GET_NEWS",
            "actualités": "GET_NEWS",
            "infos": "GET_NEWS",
            "dernières infos": "GET_NEWS"
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "GET_NEWS":
            return self._get_news()
        return False

    def _get_news(self) -> bool:
        try:
            feed = feedparser.parse(self.rss_url)
            if not feed.entries:
                self.speak("Désolé, je n'ai pas réussi à récupérer les actualités.")
                return False
            
            msg_parts = ["Voici les dernières actualités :"]
            for entry in feed.entries[:3]:
                msg_parts.append(entry.title)
            
            msg = ". ".join(msg_parts)
            print(f"📰 News: {msg}")
            
            # Emit to web UI
            try:
                from web.app import socketio
                socketio.emit('log', {'data': f'📰 {msg}'})
                socketio.emit('news_update', {'entries': [e.title for e in feed.entries[:5]]})
            except:
                pass
            
            self.speak(msg)
            return True
            
        except Exception as e:
            print(f"❌ News plugin error: {e}")
            return False

    def get_help(self):
        return """
Plugin Actualités:
  • quelles sont les nouvelles - Lit les titres
"""
