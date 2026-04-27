"""
Spotify Plugin (squelette).
Utilise `spotipy` si configuré (variables d'environnement ou token). Fournit des commandes basiques : play/pause/next/previous.

Configuration requise:
 - Exporter SPOTIPY_CLIENT_ID, SPOTIPY_CLIENT_SECRET et SPOTIPY_REDIRECT_URI dans l'environnement,
 - Autoriser l'application et récupérer un token (voir documentation Spotipy). Le flux OAuth peut être déclenché via l'interface web : ouvrez
   `http://localhost:5000` puis cliquez sur **CONNEXION** dans le widget Spotify. Après validation, le jeton est sauvegardé
   automatiquement dans `config/spotify_token.json`.

Ce fichier fournit un fallback gracieux si `spotipy` n'est pas installé ou non configuré.
"""

import os
import json
import subprocess
import webbrowser
import shutil
from .base_plugin import BasePlugin

class SpotifyPlugin(BasePlugin):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyOAuth
            self.spotipy = spotipy
            self.SpotifyOAuth = SpotifyOAuth
            self.client = None
        except Exception:
            self.spotipy = None
            self.SpotifyOAuth = None
            self.client = None

        # Token storage
        self.token_file = os.path.join('config', 'spotify_token.json')
        self._load_token()

    def _load_token(self):
        try:
            if os.path.exists(self.token_file):
                with open(self.token_file, 'r', encoding='utf-8') as f:
                    self.token = json.load(f)
                    return
        except Exception:
            pass
        self.token = None

    def _save_token(self, token_dict):
        try:
            os.makedirs(os.path.dirname(self.token_file), exist_ok=True)
            with open(self.token_file, 'w', encoding='utf-8') as f:
                json.dump(token_dict, f)
            self.token = token_dict
            return True
        except Exception:
            return False

    def get_commands(self):
        return {
            'spotify play': 'PLAY',
            'spotify pause': 'PAUSE',
            'spotify suivant': 'NEXT',
            'spotify précédent': 'PREV',
        }

    def _ensure_client(self):
        if not self.spotipy:
            return False
        if self.client:
            return True

        try:
            scope = 'user-modify-playback-state user-read-playback-state'
            
            # Use CacheFileHandler for automatic token management (saving/refreshing)
            from spotipy.cache_handler import CacheFileHandler
            cache_handler = CacheFileHandler(cache_path=self.token_file)
            
            auth_manager = self.SpotifyOAuth(
                scope=scope,
                cache_handler=cache_handler,
                open_browser=False # Don't open browser in background
            )
            
            # Check if we have a valid token or can refresh it
            token_info = cache_handler.get_cached_token()
            if not token_info:
                # If no token, we can't create a functional client yet
                # We don't want to trigger the browser flow automatically here
                return False

            self.client = self.spotipy.Spotify(auth_manager=auth_manager)
            return True
        except Exception as e:
            # Only print initialization errors once or if significant
            return False

    def _playerctl(self, command):
        """Execute a playerctl command (Jarvis extraction)."""
        import subprocess
        try:
            subprocess.run(["playerctl", "-p", "spotify", command], check=True, capture_output=True)
            return True
        except Exception:
            try:
                # Fallback to general playerctl if spotify specific fails
                subprocess.run(["playerctl", command], check=True, capture_output=True)
                return True
            except Exception:
                import pyautogui
                if command == "play-pause": pyautogui.press('playpause')
                elif command == "next": pyautogui.press('nexttrack')
                elif command == "previous": pyautogui.press('prevtrack')
                return True

    def execute(self, phrase: str, action: str, arg: str = '') -> bool:
        use_api = self._ensure_client()

        try:
            if action == 'PLAY':
                if use_api:
                    try:
                        self.client.start_playback()
                        return True
                    except Exception as e:
                        print(f"Spotify API playback failed: {e}")
                
                # Fallback Jarvis playerctl
                if not use_api or arg:
                    if arg:
                        uri = arg if arg.startswith('http') else f"https://open.spotify.com/search/{arg}"
                        import webbrowser
                        webbrowser.open(uri)
                        return True
                    else:
                        return self._playerctl("play")

            if action == 'PAUSE':
                if use_api:
                    try:
                        self.client.pause_playback()
                        return True
                    except Exception: pass
                return self._playerctl("pause")

            if action == 'NEXT':
                if use_api:
                    try:
                        self.client.next_track()
                        return True
                    except Exception: pass
                return self._playerctl("next")

            if action == 'PREV':
                if use_api:
                    try:
                        self.client.previous_track()
                        return True
                    except Exception: pass
                return self._playerctl("previous")
                
        except Exception as e:
            print(f"Spotify execution error: {e}")
            return False

        return False

    def get_playback_status(self):
        """Get the current playback status for the dashboard widget."""
        # Use a flag to avoid repetitive log spam
        if not hasattr(self, '_last_spotify_error_time'):
            self._last_spotify_error_time = 0
        
        import time
        now = time.time()

        if not self._ensure_client():
            # Only log every 10 minutes if not authorized to avoid spam
            if now - self._last_spotify_error_time > 600:
                print("Spotify: Not authorized (waiting for login)")
                self._last_spotify_error_time = now
            return None
        
        try:
            current = self.client.current_playback()
            if not current or not current.get('item'):
                return {'is_playing': False, 'item': None}
                
            item = current['item']
            artists = ", ".join([a['name'] for a in item.get('artists', [])])
            image = ""
            if item.get('album') and item['album'].get('images'):
                image = item['album']['images'][0]['url']
                
            return {
                'is_playing': current.get('is_playing', False),
                'progress_ms': current.get('progress_ms', 0),
                'duration_ms': item.get('duration_ms', 1),
                'item': {
                    'name': item.get('name', 'Unknown'),
                    'artists': artists,
                    'image': image
                }
            }
        except Exception as e:
            # Detect 401 specifically to throttle logs
            err_str = str(e)
            if "401" in err_str or "expired" in err_str.lower():
                if now - self._last_spotify_error_time > 300: # Log 401 every 5 mins
                    print(f"Spotify session expired: {err_str}")
                    self._last_spotify_error_time = now
            else:
                print(f"Spotify status error: {e}")
            return None
