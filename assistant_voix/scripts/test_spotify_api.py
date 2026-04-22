import json
import os
from spotipy import Spotify

TOKEN_FILE = os.path.join('config', 'spotify_token.json')
if not os.path.exists(TOKEN_FILE):
    print('no token file')
    raise SystemExit(1)

token = json.load(open(TOKEN_FILE, 'r', encoding='utf-8'))
access = token.get('access_token')
if not access:
    print('no access token')
    raise SystemExit(1)

sp = Spotify(auth=access)
try:
    current = sp.current_playback()
    print('current_playback:', current)
except Exception as e:
    print('current_playback error:', type(e), e)

try:
    res = sp.start_playback()
    print('start_playback res:', res)
except Exception as e:
    print('start_playback error:', type(e), e)

try:
    devices = sp.devices()
    print('devices:', devices)
except Exception as e:
    print('devices error:', type(e), e)
