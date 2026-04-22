"""
Web Plugin.
Handles web-related commands like searches and opening websites.
"""

import os
import urllib.parse
from .base_plugin import BasePlugin


class WebPlugin(BasePlugin):
    """Plugin for web commands."""
    
    def get_commands(self):
        """Get web commands."""
        return {
            "recherche *": "SEARCH_GOOGLE",
            "recherche google *": "SEARCH_GOOGLE",
            "recherche duckduckgo *": "SEARCH_DUCKDUCKGO",
            "ouvre le navigateur": "OPEN_BROWSER",
            "va sur *": "OPEN_URL",
            "youtube *": "SEARCH_YOUTUBE",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute web command."""
        try:
            if action == "SEARCH_GOOGLE":
                query = urllib.parse.quote(arg)
                os.system(f"xdg-open 'https://www.google.com/search?q={query}' &")
                return True
            
            elif action == "SEARCH_DUCKDUCKGO":
                query = urllib.parse.quote(arg)
                os.system(f"xdg-open 'https://duckduckgo.com/?q={query}' &")
                return True
            
            elif action == "OPEN_BROWSER":
                os.system("xdg-open https://www.google.com &")
                return True
            
            elif action == "OPEN_URL":
                # Add https:// if not present
                url = arg if arg.startswith(('http://', 'https://')) else f"https://{arg}"
                os.system(f"xdg-open '{url}' &")
                return True
            
            elif action == "SEARCH_YOUTUBE":
                query = urllib.parse.quote(arg)
                os.system(f"xdg-open 'https://www.youtube.com/results?search_query={query}' &")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Web plugin error: {e}")
            return False
    
    def get_help(self):
        """Get help for web plugin."""
        return """
Plugin Web - Commandes disponibles:
  • recherche [terme] - Recherche sur Google
  • recherche google [terme] - Recherche sur Google
  • recherche duckduckgo [terme] - Recherche sur DuckDuckGo
  • ouvre le navigateur - Ouvre le navigateur web
  • va sur [site] - Ouvre un site web
  • youtube [terme] - Recherche sur YouTube
"""
