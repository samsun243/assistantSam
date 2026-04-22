import json
import os
from spotipy.oauth2 import SpotifyOAuth
from spotipy import Spotify

CLIENT_ID = "0134c587c099483ca886987f3b667fb8"
CLIENT_SECRET = "d75ba3f9a0724c698af8b1714c4cac70"
REDIRECT_URI = "http://127.0.0.1:5000/api/spotify/callback"
SCOPE = 'user-modify-playback-state user-read-playback-state'
TOKEN_FILE = os.path.join('config', 'spotify_token.json')

if not os.path.exists(TOKEN_FILE):
    print('no token file')
    raise SystemExit(1)

with open(TOKEN_FILE, 'r', encoding='utf-8') as f:
    token = json.load(f)

refresh = token.get('refresh_token')
if not refresh:
    print('no refresh token')
    raise SystemExit(1)

sp_oauth = SpotifyOAuth(client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT_URI, scope=SCOPE)
try:
    new_token = sp_oauth.refresh_access_token(refresh)
    print('refreshed token keys:', list(new_token.keys()))
    # persist
    with open(TOKEN_FILE, 'w', encoding='utf-8') as f:
        json.dump(new_token, f)
    access = new_token.get('access_token')
    sp = Spotify(auth=access)
    try:
        devices = sp.devices()
        print('devices:', devices)
    except Exception as e:
        print('devices error:', type(e), e)
    try:
        res = sp.start_playback()
        print('start_playback res:', res)
    except Exception as e:
        print('start_playback error:', type(e), e)
except Exception as e:
    print('refresh error:', type(e), e)
