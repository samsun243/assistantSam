from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import logging
import json
import threading

# Thread lock for assistant startup
startup_lock = threading.Lock()

# Configure logging for Flask
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

import threading
import time
import base64
import io
import mss
import sys
import os
import json
import socket
from PIL import Image

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# Add parent directory to path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.platform_manager import PlatformManager
from utils.logger import get_logger

logger = get_logger()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
# Helper for socketio
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global reference to assistant (set from main.py)
assistant_ref = None

platform_manager = PlatformManager()
remote_view_active = False
remote_view_lock = threading.Lock()


def _validate_token_request(req):
    """Return (True, None) if ok, or (False, response_tuple) if unauthorized."""
    token = None
    if 'X-API-Token' in req.headers:
        token = req.headers.get('X-API-Token')
    else:
        try:
            body = req.get_json(silent=True) or {}
            token = body.get('token')
        except Exception:
            token = None

    try:
        if assistant_ref and 'remote' in assistant_ref.plugin_manager.plugins:
            remote_plugin = assistant_ref.plugin_manager.plugins['remote']
            if getattr(remote_plugin, 'token', None):
                if not token or not remote_plugin.validate_token(token):
                    return False, (jsonify({'error': 'Unauthorized'}), 401)
    except Exception:
        logger.warning('Token validation check failed')

    return True, None


def _ensure_assistant_running(req):
    """Check if assistant is running for legitimate web requests.

    Returns (True, None) if assistant is ready, or (False, response) to return from endpoint.
    Unlike previous version, this DOES NOT automatically start the assistant, to avoid
    unintended PC microphone activation when using the web/mobile interface.
    """
    ok, resp = _validate_token_request(req)
    if not ok:
        return False, resp

    if assistant_ref:
        if not getattr(assistant_ref, 'running', False):
            # We no longer auto-start here.
            # Return True but the caller must handle the 'not running' state if needed.
            return True, None
        return True, None
    else:
        return False, (jsonify({'error': 'Assistant not initialized on server'}), 503)


def ensure_running_endpoint(func):
    """Decorator for endpoints: ensure assistant is running or start it.

    If the assistant cannot be started, returns the appropriate response.
    """
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        ok, resp = _ensure_assistant_running(request)
        if not ok:
            return resp
        return func(*args, **kwargs)

    return wrapper

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/favicon.ico')
def favicon():
    from flask import send_from_directory
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.png', mimetype='image/png')

@app.route('/api/status')
def get_status():
    global mic_source
    local_ip = get_local_ip()
    # Attempt to read dynamic tunnel URL from data/tunnel_url.txt (last line only)
    tunnel_url = None
    tunnel_path = '/home/samson/argentIA/data/tunnel_url.txt'
    if os.path.exists(tunnel_path):
        try:
            with open(tunnel_path, 'rb') as f:
                raw = f.read().decode('utf-8', errors='ignore').replace('\x00', '')
                lines = [l.strip() for l in raw.splitlines() if l.strip().startswith('https://')]
                if lines:
                    tunnel_url = lines[-1]
        except: pass

    is_running = assistant_ref is not None and getattr(assistant_ref, 'running', False)

    return jsonify({
        'status': 'online' if is_running else 'offline',
        'os': platform_manager.os_name,
        'platform': sys.platform,
        'local_ip': local_ip,
        'tailscale_ip': '100.66.196.67',
        'mobile_url': tunnel_url if tunnel_url else f"http://{local_ip}:5000",
        'mic_source': mic_source,
        'has_tunnel': bool(tunnel_url)
    })

# --- OMEGA Trading State ---
trading_processes = {}

@app.route('/api/command', methods=['POST'])
def send_command():
    data = request.json
    command = data.get('command')
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400

    ok, resp = _ensure_assistant_running(request)
    if not ok:
        return resp

    logger.info(f"🌍 Web Command: {command}")
    
    # Execute command via assistant if available
    if assistant_ref:
        # We simulate a command execution directly
        assistant_ref.handle_command(command)
        return jsonify({'status': 'executed', 'command': command})
    else:
        return jsonify({'error': 'Assistant not initialized'}), 503


@app.route('/api/profiles', methods=['GET', 'POST'])
def profiles_api():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    pm = assistant_ref.plugin_manager
    if 'profiles' not in pm.plugins:
        return jsonify({'error': 'Profiles plugin not loaded'}), 404
    plugin = pm.plugins['profiles']

    if request.method == 'GET':
        return jsonify(plugin.profiles)

    data = request.json or {}
    name = data.get('name')
    commands = data.get('commands')
    if not name or not isinstance(commands, dict):
        return jsonify({'error': 'Invalid payload'}), 400
    plugin.create_profile(name, commands)
    return jsonify({'status': 'created', 'name': name})


@app.route('/api/profiles/<name>', methods=['DELETE'])
def profiles_delete(name):
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    pm = assistant_ref.plugin_manager
    if 'profiles' not in pm.plugins:
        return jsonify({'error': 'Profiles plugin not loaded'}), 404
    plugin = pm.plugins['profiles']
    plugin.delete_profile(name)
    return jsonify({'status': 'deleted', 'name': name})


@app.route('/api/spotify', methods=['POST'])
def spotify_control():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    data = request.json or {}
    action = data.get('action')
    if not action:
        return jsonify({'error': 'No action provided'}), 400
    pm = assistant_ref.plugin_manager
    if 'spotify' not in pm.plugins:
        return jsonify({'error': 'Spotify plugin not loaded'}), 404
    plugin = pm.plugins['spotify']
    # Map simple actions
    mapping = {'play': 'PLAY', 'pause': 'PAUSE', 'next': 'NEXT', 'prev': 'PREV'}
    act = mapping.get(action.lower())
    if not act:
        return jsonify({'error': 'Unknown action'}), 400
    ok = plugin.execute(action, act)
    return jsonify({'status': 'ok' if ok else 'failed'})


@app.route('/api/spotify/auth', methods=['GET'])
def spotify_auth():
    pm = assistant_ref.plugin_manager
    if 'spotify' not in pm.plugins:
        return jsonify({'error': 'Spotify plugin not loaded'}), 404
    plugin = pm.plugins['spotify']
    if not getattr(plugin, 'SpotifyOAuth', None):
        return jsonify({'error': 'Spotify not configured on server'}), 400
    try:
        sp_oauth = plugin.SpotifyOAuth(scope='user-modify-playback-state user-read-playback-state')
        auth_url = sp_oauth.get_authorize_url()
        return jsonify({'auth_url': auth_url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/spotify/callback', methods=['GET'])
def spotify_callback():
    code = request.args.get('code')
    if not code:
        return jsonify({'error': 'missing code'}), 400
    pm = assistant_ref.plugin_manager
    if 'spotify' not in pm.plugins:
        return jsonify({'error': 'Spotify plugin not loaded'}), 404
    plugin = pm.plugins['spotify']
    if not getattr(plugin, 'SpotifyOAuth', None):
        return jsonify({'error': 'Spotify not configured on server'}), 400
    try:
        sp_oauth = plugin.SpotifyOAuth(scope='user-modify-playback-state user-read-playback-state')
        token_info = sp_oauth.get_access_token(code)
        saved = plugin._save_token(token_info)
        if not saved:
            return jsonify({'error': 'failed to save token'}), 500
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/spotify/open', methods=['POST'])
def spotify_open():
    """Open a Spotify URL/URI on the server host as a fallback for non-Premium users."""
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    data = request.json or {}
    uri = data.get('uri')
    if not uri:
        return jsonify({'error': 'No uri provided'}), 400
    ok, resp = _ensure_assistant_running(request)
    if not ok:
        return resp
    pm = assistant_ref.plugin_manager
    if 'spotify' not in pm.plugins:
        return jsonify({'error': 'Spotify plugin not loaded'}), 404
    plugin = pm.plugins['spotify']
    try:
        # If plugin exposes _open_uri use it, else try execute with arg
        if getattr(plugin, '_open_uri', None):
            ok = plugin._open_uri(uri)
            return jsonify({'status': 'opened' if ok else 'failed'})
        else:
            ok = plugin.execute('web', 'PLAY', uri)
            return jsonify({'status': 'opened' if ok else 'failed'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/spotify/status', methods=['GET'])
def spotify_status():
    pm = assistant_ref.plugin_manager
    if 'spotify' not in pm.plugins:
        return jsonify({'error': 'Spotify plugin not loaded'}), 404
    plugin = pm.plugins['spotify']
    if not getattr(plugin, 'get_playback_status', None):
        return jsonify({'error': 'Method not available'}), 400
    try:
        status = plugin.get_playback_status()
        if status is None:
            return jsonify({'configured': False})
        return jsonify({'configured': True, 'playback': status})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/plugins/load', methods=['POST'])
def api_plugins_load():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    data = request.json or {}
    plugin_name = data.get('plugin')
    if not plugin_name:
        return jsonify({'error': 'No plugin provided'}), 400

    ok2, resp2 = _ensure_assistant_running(request)
    if not ok2:
        return resp2

    pm = assistant_ref.plugin_manager
    if plugin_name in pm.plugins:
        return jsonify({'status': 'already_loaded', 'plugin': plugin_name})

    try:
        pm.load_plugin(plugin_name)
        # Persist plugin in config.enabled
        enabled = assistant_ref.config.get('plugins.enabled', []) or []
        if plugin_name not in enabled:
            enabled.append(plugin_name)
            assistant_ref.config.set('plugins.enabled', enabled)
        return jsonify({'status': 'loaded', 'plugin': plugin_name})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/calendar/events', methods=['GET'])
def calendar_events():
    if not assistant_ref:
        return jsonify({'error': 'No assistant'}), 503
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    pm = assistant_ref.plugin_manager
    if 'calendar' not in pm.plugins:
        return jsonify({'error': 'Calendar plugin not loaded'}), 404
    plugin = pm.plugins['calendar']
    # Skeleton: plugin should provide list_events()
    try:
        events = plugin.list_events() if hasattr(plugin, 'list_events') else []
        return jsonify({'events': events})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/token', methods=['GET', 'POST', 'DELETE'])
def admin_token():
    """Get/set/delete server-side API token stored in config/api_token.txt.
    - GET: returns whether a token is set (no token value returned)
    - POST: set token. If a token already exists, requires current token via X-API-Token or body.current_token
    - DELETE: delete token (requires valid token)
    """
    token_file = os.path.join('config', 'api_token.txt')

    if request.method == 'GET':
        exists = os.path.exists(token_file)
        return jsonify({'exists': exists})

    if request.method == 'POST':
        data = request.json or {}
        new_token = data.get('token')
        if not new_token:
            return jsonify({'error': 'No token provided'}), 400

        # If existing token, require current token
        if os.path.exists(token_file):
            ok, resp = _validate_token_request(request)
            if not ok:
                return resp

        os.makedirs('config', exist_ok=True)
        try:
            with open(token_file, 'w', encoding='utf-8') as f:
                f.write(new_token.strip())
        except Exception as e:
            return jsonify({'error': str(e)}), 500

        # Reload remote plugin if loaded
        try:
            if assistant_ref and 'remote' in assistant_ref.plugin_manager.plugins:
                assistant_ref.plugin_manager.plugins['remote'].token = new_token.strip()
        except Exception:
            pass

        return jsonify({'status': 'saved'})

    # DELETE
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    try:
        if os.path.exists(token_file):
            os.remove(token_file)
        if assistant_ref and 'remote' in assistant_ref.plugin_manager.plugins:
            assistant_ref.plugin_manager.plugins['remote'].token = None
        return jsonify({'status': 'deleted'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/volume', methods=['POST'])
def set_volume():
    data = request.json
    volume = data.get('volume')
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    if volume is not None:
        platform_manager.set_volume(int(volume))
        return jsonify({'status': 'ok'})
    return jsonify({'error': 'No volume provided'}), 400

@app.route('/api/system/media', methods=['POST'])
def media_control():
    data = request.json
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    action = data.get('action')
    if action == 'playpause':
        platform_manager.media_play_pause()
    elif action == 'next':
        platform_manager.media_next()
    elif action == 'prev':
        platform_manager.media_previous()
    elif action == 'stop':
        platform_manager.media_stop()
    return jsonify({'status': 'ok'})
    
@app.route('/api/system/control', methods=['POST'])
def system_control():
    data = request.json
    action = data.get('action')
    arg = data.get('arg', '')
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
        
    global platform_manager
    if action == 'scroll_up':
        platform_manager.scroll_up(10)
    elif action == 'scroll_down':
        platform_manager.scroll_down(10)
    elif action == 'click':
        try:
            import pyautogui
            import os
            if 'DISPLAY' not in os.environ:
                os.environ['DISPLAY'] = ':0'
            if 'XAUTHORITY' not in os.environ:
                os.environ['XAUTHORITY'] = os.path.expanduser('~/.Xauthority')
            pyautogui.click()
        except:
            pass
    elif action == 'unlock':
        # Trigger UNLOCK mode via assistant
        if assistant_ref:
            assistant_ref.handle_command("déverrouille")
    elif action == 'enter':
        platform_manager.press_key('enter')
        
    return jsonify({'status': 'ok'})


@app.route('/api/voice/status', methods=['GET'])
def voice_status():
    if assistant_ref:
        return jsonify({'running': assistant_ref.running, 'mic_source': mic_source})
    return jsonify({'running': False, 'mic_source': mic_source})

@app.route('/api/voice/start', methods=['POST'])
def start_voice():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    logger.info('🔊 /api/voice/start called')
    if assistant_ref:
        try:
            with startup_lock:
                logger.debug(f'🔍 assistant_ref present, running={getattr(assistant_ref, "running", None)}')
                if not assistant_ref.running:
                    # Set running to True IMMEDIATELY to prevent double clicks during Vosk load
                    assistant_ref.running = True
                    # Run in separate thread to not block flask
                    threading.Thread(target=assistant_ref.start, daemon=True).start()
                    logger.info('🟢 Assistant start thread launched')
                else:
                    logger.info('ℹ️ Assistant already running')
            return jsonify({'status': 'started'})
        except Exception as e:
            logger.error(f'Error starting assistant: {e}')
            return jsonify({'error': str(e)}), 500
    logger.error('/api/voice/start: no assistant_ref')
    return jsonify({'error': 'No assistant'}), 503

@app.route('/api/voice/stop', methods=['POST'])
def stop_voice():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    logger.info('🔇 /api/voice/stop called')
    if assistant_ref:
        try:
            logger.debug(f'🔍 assistant_ref present, running={getattr(assistant_ref, "running", None)}')
            if assistant_ref.running:
                assistant_ref.stop()
                logger.info('🛑 Assistant stop requested')
            return jsonify({'status': 'stopped'})
        except Exception as e:
            logger.error(f'Error stopping assistant: {e}')
            return jsonify({'error': str(e)}), 500
    logger.error('/api/voice/stop: no assistant_ref')
    return jsonify({'error': 'No assistant'}), 503


@app.route('/api/chat', methods=['POST'])
def chat_api():
    data = request.json or {}
    message = data.get('message')
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    if not assistant_ref or not assistant_ref.brain:
        return jsonify({'error': 'Brain not initialized'}), 503
        
    try:
        # 1. Try to execute as a command first
        executed = False
        if assistant_ref and assistant_ref.executor:
            # Check if it matches a known command
            executed = assistant_ref.executor.execute(message)
        
        if executed:
            return jsonify({
                'response': f"Commande exécutée avec succès : {message}",
                'stats': {'tps': 0, 'tokens': 0, 'executed': True}
            })

        # 2. Otherwise, think and answer
        response = assistant_ref.brain.think_and_answer(message)
        return jsonify({
            'response': response,
            'stats': assistant_ref.brain.last_stats
        })
    except Exception as e:
        logger.error(f"Chat API error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/chat/mode', methods=['POST'])
def set_chat_mode():
    data = request.json or {}
    mode = data.get('mode')
    if not mode:
        return jsonify({'error': 'No mode provided'}), 400
    
    if not assistant_ref or not assistant_ref.brain:
        return jsonify({'error': 'Brain not initialized'}), 503
        
    if assistant_ref.brain.set_mode(mode):
        return jsonify({'status': 'ok', 'mode': mode})
    return jsonify({'error': 'Invalid mode'}), 400


@app.route('/api/system/os', methods=['GET', 'POST'])
def system_os():
    """Get or set the effective OS override used by PlatformManager."""
    global platform_manager
    if request.method == 'GET':
        return jsonify({'os': platform_manager.os_name, 'override': getattr(platform_manager, 'os_override', None)})

    data = request.json or {}
    new_os = data.get('os')
    if not new_os:
        return jsonify({'error': 'No os provided'}), 400

    try:
        platform_manager.set_os_override(new_os)
        return jsonify({'status': 'ok', 'os': platform_manager.os_name})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Mic Source API ---
mic_source = 'pc'  # 'pc' or 'web'

@app.route('/api/mic/source', methods=['GET'])
def get_mic_source():
    return jsonify({'source': mic_source})

@app.route('/api/mic/source', methods=['POST'])
def set_mic_source():
    global mic_source
    data = request.json
    new_source = data.get('source')

    if new_source not in ('pc', 'web'):
        return jsonify({'error': 'Invalid source. Use "pc" or "web"'}), 400

    if new_source == mic_source:
        return jsonify({'source': mic_source, 'changed': False})

    mic_source = new_source

    if assistant_ref:
        if mic_source == 'web':
            # Stop local mic so the browser mic becomes the sole input
            if assistant_ref.recognizer:
                try:
                    assistant_ref.recognizer.stop()
                except Exception:
                    pass
            socketio.emit('mic_source', {'source': 'web'})
        else:
            # Re-enable local mic (restart recognizer if assistant is running)
            if assistant_ref.running:
                threading.Thread(target=_restart_pc_mic, daemon=True).start()
            socketio.emit('mic_source', {'source': 'pc'})

    return jsonify({'source': mic_source, 'changed': True})

def _restart_pc_mic():
    """Restart the local speech recognizer after switching back to PC mic."""
    import time
    time.sleep(0.5)
    if assistant_ref and assistant_ref.running:
        try:
            from core import SpeechRecognizer
            sr_config = assistant_ref.config.get('speech_recognition', {})
            assistant_ref.recognizer = SpeechRecognizer(
                model_path=assistant_ref.config.get('model_path'),
                sample_rate=sr_config.get('sample_rate', 16000),
                wake_word=assistant_ref.config.get('wake_word'),
                callback=assistant_ref._speech_callback
            )
            assistant_ref.recognizer.start()
        except Exception as e:
            logger.error(f"Erreur redémarrage micro PC : {e}")

# --- Macros API ---
MACROS_FILE = 'scripts/macros.json'

@app.route('/api/macros', methods=['GET'])
def get_macros():
    if os.path.exists(MACROS_FILE):
        try:
            with open(MACROS_FILE, 'r', encoding='utf-8') as f:
                return jsonify(json.load(f))
        except:
            return jsonify({})
    return jsonify({})

@app.route('/api/macros', methods=['POST'])
def save_macro():
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    data = request.json
    name = data.get('name')
    commands = data.get('commands') # List of shell commands
    
    if not name or not isinstance(commands, list):
        return jsonify({'error': 'Invalid macro data'}), 400
        
    macros = {}
    if os.path.exists(MACROS_FILE):
        try:
            with open(MACROS_FILE, 'r', encoding='utf-8') as f:
                macros = json.load(f)
        except: pass
        
    macros[name] = commands
    os.makedirs(os.path.dirname(MACROS_FILE), exist_ok=True)
    with open(MACROS_FILE, 'w', encoding='utf-8') as f:
        json.dump(macros, f, indent=2, ensure_ascii=False)
        
    # Reload macros in plugin if possible
    if assistant_ref and 'automation' in assistant_ref.plugin_manager.plugins:
        assistant_ref.plugin_manager.plugins['automation'].macros = macros
    
    return jsonify({'status': 'saved'})

@app.route('/api/macros/<name>', methods=['DELETE'])
def delete_macro(name):
    ok, resp = _validate_token_request(request)
    if not ok:
        return resp
    if os.path.exists(MACROS_FILE):
        try:
            with open(MACROS_FILE, 'r', encoding='utf-8') as f:
                macros = json.load(f)
            if name in macros:
                del macros[name]
                with open(MACROS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(macros, f, indent=2, ensure_ascii=False)
                return jsonify({'status': 'deleted'})
        except: pass
    return jsonify({'error': 'Macro not found'}), 404

# --- Notes API ---
NOTES_FILE = 'data/notes.json'

@app.route('/api/notes', methods=['GET'])
def get_notes():
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, 'r', encoding='utf-8') as f:
                return jsonify(json.load(f))
        except: pass
    return jsonify([])

@app.route('/api/notes', methods=['POST'])
def add_note():
    data = request.json
    text = data.get('text')
    if not text: return jsonify({'error': 'No text'}), 400
    
    notes = []
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, 'r', encoding='utf-8') as f:
                notes = json.load(f)
        except: pass
    
    notes.append(text)
    os.makedirs(os.path.dirname(NOTES_FILE), exist_ok=True)
    with open(NOTES_FILE, 'w', encoding='utf-8') as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)
    
    return jsonify({'status': 'added'})

# --- Cloud Clipboard API ---
@app.route('/api/clipboard', methods=['GET'])
def get_clipboard():
    """Reads the current OS clipboard."""
    global platform_manager
    try:
        content = platform_manager.read_clipboard()
        return jsonify({'text': content or ""})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clipboard', methods=['POST'])
def set_clipboard():
    """Writes to the OS clipboard."""
    global platform_manager
    data = request.json or {}
    text = data.get('text', '')
    try:
        if text:
            platform_manager.write_clipboard(text)
            return jsonify({'status': 'copied'})
        else:
            platform_manager.clear_clipboard()
            return jsonify({'status': 'cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Trading OMEGA API ---
@app.route('/api/trading/start', methods=['POST'])
def start_trading():
    data = request.json or {}
    mode = data.get('mode')
    if mode not in ['crypto', 'deriv', 'all']:
        return jsonify({'error': 'Invalid mode'}), 400
        
    if mode in trading_processes and trading_processes[mode].poll() is None:
        return jsonify({'status': 'already_running'})
        
    import subprocess
    import os
    env = os.environ.copy()
    env["PYTHONPATH"] = "/home/samson/argentIA"
    
    # Run main.py with the proper mode
    process = subprocess.Popen(
        ['python3', 'main.py', '--mode', mode],
        cwd='/home/samson/argentIA',
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env
    )
    trading_processes[mode] = process
    logger.info(f"🚀 OMEGA Bot started in {mode} mode (PID: {process.pid})")
    
    return jsonify({'status': 'started'})

@app.route('/api/trading/stop', methods=['POST'])
def stop_trading():
    data = request.json or {}
    mode = data.get('mode')
    if mode in trading_processes:
        process = trading_processes[mode]
        if process.poll() is None:
            process.terminate()
            logger.info(f"🛑 OMEGA Bot stopped: {mode} mode")
            return jsonify({'status': 'stopped'})
    return jsonify({'status': 'not_running'})

@app.route('/api/trading/status', methods=['GET'])
def get_trading_status():
    status = {}
    for mode in ['crypto', 'deriv', 'all']:
        if mode in trading_processes and trading_processes[mode].poll() is None:
            status[mode] = True
        else:
            status[mode] = False
    # Add brain stats if available
    if assistant_ref and assistant_ref.brain:
        status.update({
            'chat_mode': assistant_ref.brain.current_mode,
            'brain_stats': assistant_ref.brain.last_stats
        })
        
    return jsonify(status)

# --- Calendar API ---
@app.route('/api/calendar', methods=['GET'])
def get_calendar():
    if not assistant_ref: return jsonify([])
    pm = assistant_ref.plugin_manager
    if 'calendar' in pm.plugins:
        return jsonify(pm.plugins['calendar'].get_all_events())
    return jsonify([])

@app.route('/api/calendar', methods=['POST'])
@ensure_running_endpoint
def add_calendar():
    data = request.json or {}
    pm = assistant_ref.plugin_manager
    if 'calendar' in pm.plugins:
        ok = pm.plugins['calendar'].add_event(
            data.get('date', ''), 
            data.get('time', ''), 
            data.get('title', 'Nouvel Event')
        )
        return jsonify({'status': 'added' if ok else 'failed'})
    return jsonify({'error': 'Plugin not loaded'}), 404

@app.route('/api/calendar/<event_id>', methods=['DELETE'])
@ensure_running_endpoint
def delete_calendar(event_id):
    pm = assistant_ref.plugin_manager
    if 'calendar' in pm.plugins:
        ok = pm.plugins['calendar'].delete_event(event_id)
        return jsonify({'status': 'deleted' if ok else 'failed'})
    return jsonify({'error': 'Plugin not loaded'}), 404

# --- Timers API ---
@app.route('/api/timers', methods=['GET'])
def get_timers():
    if not assistant_ref: return jsonify([])
    pm = assistant_ref.plugin_manager
    if 'reminder' in pm.plugins:
        return jsonify(pm.plugins['reminder'].get_active_timers())
    return jsonify([])

@app.route('/api/timers', methods=['POST'])
@ensure_running_endpoint
def add_timer():
    data = request.json or {}
    pm = assistant_ref.plugin_manager
    if 'reminder' in pm.plugins:
        tid = pm.plugins['reminder'].add_timer(
            data.get('task', 'Minuteur'), 
            int(data.get('seconds', 60))
        )
        return jsonify({'status': 'added', 'id': tid})
    return jsonify({'error': 'Plugin not loaded'}), 404

@app.route('/api/timers/<timer_id>', methods=['DELETE'])
@ensure_running_endpoint
def delete_timer(timer_id):
    pm = assistant_ref.plugin_manager
    if 'reminder' in pm.plugins:
        ok = pm.plugins['reminder'].delete_timer(timer_id)
        return jsonify({'status': 'deleted' if ok else 'failed'})
    return jsonify({'error': 'Plugin not loaded'}), 404

# --- File Manager API ---
@app.route('/api/files/list', methods=['GET'])
def list_files():
    import os
    path = request.args.get('path', os.path.expanduser('~'))
    if assistant_ref and 'file_manager' in assistant_ref.plugin_manager.plugins:
        return jsonify(assistant_ref.plugin_manager.plugins['file_manager'].list_directory(path))
    # Fallback: list directory without plugin
    try:
        items = []
        for entry in sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower())):
            items.append({'name': entry.name, 'path': entry.path, 'is_dir': entry.is_dir()})
        return jsonify({'path': path, 'items': items})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/files/search', methods=['GET'])
def search_files():
    import subprocess
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    if assistant_ref and 'file_manager' in assistant_ref.plugin_manager.plugins:
        return jsonify(assistant_ref.plugin_manager.plugins['file_manager'].search_files(query))
    # Fallback: use find command
    try:
        result = subprocess.run(
            ['find', os.path.expanduser('~'), '-name', f'*{query}*', '-maxdepth', '5'],
            capture_output=True, text=True, timeout=10
        )
        items = [{'name': p.split('/')[-1], 'path': p, 'is_dir': os.path.isdir(p)}
                 for p in result.stdout.strip().split('\n') if p]
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/files/open', methods=['POST'])
def open_file():
    data = request.json
    path = data.get('path')
    if assistant_ref and 'file_manager' in assistant_ref.plugin_manager.plugins:
        return jsonify(assistant_ref.plugin_manager.plugins['file_manager'].open_file(path))
    # Fallback: use xdg-open
    import subprocess
    try:
        subprocess.Popen(['xdg-open', path])
        return jsonify({'status': 'opened', 'path': path})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/security/snapshot', methods=['GET'])
def get_security_snapshot():
    """Returns the latest webcam snapshot."""
    snapshot_dir = os.path.join('data', 'snapshots')
    
    # Check if directory and files exist
    files = []
    if os.path.exists(snapshot_dir):
        files = [os.path.join(snapshot_dir, f) for f in os.listdir(snapshot_dir) if f.endswith('.jpg')]
    
    from flask import send_file
    import io

    if not files:
        # Return a 1x1 transparent pixel to avoid console 404s
        pixel = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        return send_file(io.BytesIO(pixel), mimetype='image/png')
    
    latest_file = max(files, key=os.path.getmtime)
    return send_file(latest_file, mimetype='image/jpeg')


# --- History API ---
@app.route('/api/history/inferred', methods=['GET'])
def get_inferred_history():
    """Return recent inferred command entries from history."""
    if assistant_ref and hasattr(assistant_ref, 'executor'):
        hist = [e for e in assistant_ref.executor.history if e.get('inferred')]
        # sort newest first and limit to 50
        hist = sorted(hist, key=lambda x: x['timestamp'], reverse=True)[:50]
        return jsonify(hist)
    return jsonify([])


# --- Security Settings API ---
@app.route('/api/security/settings', methods=['GET'])
def get_security_settings():
    if assistant_ref:
        cfg = assistant_ref.config
        return jsonify({
            'auto_execute_inferred_commands': bool(cfg.get('security.auto_execute_inferred_commands', False)),
            'use_ai_fallback': bool(cfg.get('security.use_ai_fallback', False)),
            'ai_model': cfg.get('security.ai_model', '')
        })
    return jsonify({'error': 'No assistant'}), 503


@app.route('/api/security/settings', methods=['POST'])
def update_security_settings():
    data = request.json or {}
    if assistant_ref:
        if 'auto_execute_inferred_commands' in data:
            assistant_ref.config.set('security.auto_execute_inferred_commands', bool(data['auto_execute_inferred_commands']))
        if 'use_ai_fallback' in data:
            assistant_ref.config.set('security.use_ai_fallback', bool(data['use_ai_fallback']))
        if 'ai_model' in data:
            assistant_ref.config.set('security.ai_model', str(data['ai_model']))
        return jsonify({'status': 'updated'})
    return jsonify({'error': 'No assistant'}), 503


# --- TTS Settings API ---
@app.route('/api/tts/settings', methods=['GET'])
def get_tts_settings():
    if assistant_ref and assistant_ref.tts:
        return jsonify({
            'rate': assistant_ref.tts.rate,
            'volume': assistant_ref.tts.volume,
            'voices': assistant_ref.tts.get_available_voices()
        })
    return jsonify({'error': 'TTS not loaded'}), 503

@app.route('/api/tts/settings', methods=['POST'])
def update_tts_settings():
    data = request.json
    if assistant_ref and assistant_ref.tts:
        if 'rate' in data:
            assistant_ref.tts.set_rate(int(data['rate']))
        if 'volume' in data:
            assistant_ref.tts.set_volume(float(data['volume']))
        if 'voice' in data:
            assistant_ref.tts.set_voice(data['voice'])
        return jsonify({'status': 'updated'})
    return jsonify({'error': 'TTS not loaded'}), 503

# SocketIO Events
@socketio.on('connect')
def test_connect():
    emit('log', {'data': 'Client connected'})

def notify(message, type='info'):
    """Broadcasts a notification to all connected clients."""
    socketio.emit('notification', {'message': message, 'type': type})

# ---------- Background Data Threads ----------

def _get_sys_stats():
    """Get system stats via psutil (no plugin dependency)."""
    import psutil
    try:
        temp = 0
        try:
            temps = psutil.sensors_temperatures()
            for name in ['coretemp', 'cpu_thermal', 'k10temp']:
                if name in temps:
                    temp = temps[name][0].current
                    break
        except Exception:
            pass
        uptime_s = int(time.time() - psutil.boot_time())
        h, rem = divmod(uptime_s, 3600)
        m, _ = divmod(rem, 60)
        return {
            'cpu': psutil.cpu_percent(interval=None),
            'ram': psutil.virtual_memory().percent,
            'disk': psutil.disk_usage('/').percent,
            'temp': round(temp, 1),
            'uptime': f"{h}h {m}m"
        }
    except Exception as e:
        return {'cpu': 0, 'ram': 0, 'disk': 0, 'temp': 0, 'uptime': 'N/A'}

def _get_weather(city='auto'):
    """Fetch weather from wttr.in (no API key)."""
    import urllib.request
    try:
        url = f"https://wttr.in/{city}?format=3&lang=fr"
        with urllib.request.urlopen(url, timeout=8) as r:
            return r.read().decode('utf-8').strip()
    except Exception:
        return None

def _get_news():
    """Fetch latest news headlines from Google News RSS."""
    import urllib.request
    import xml.etree.ElementTree as ET
    try:
        url = "https://news.google.com/rss?hl=fr&gl=FR&ceid=FR:fr"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            tree = ET.parse(r)
        items = tree.findall('.//item/title')
        return [i.text for i in items[:5] if i.text]
    except Exception:
        return []

def monitoring_thread():
    """Continuously broadcasts sys stats, weather, and news via SocketIO."""
    weather_interval = 300   # 5 min
    news_interval    = 600   # 10 min
    last_weather = 0
    last_news    = 0

    while True:
        now = time.time()

        # --- System Stats (every 2 s) ---
        if assistant_ref and 'system_monitor' in assistant_ref.plugin_manager.plugins:
            stats = assistant_ref.plugin_manager.plugins['system_monitor'].get_stats()
        else:
            stats = _get_sys_stats()
        socketio.emit('sys_stats', stats)

        # --- Weather (every 5 min) ---
        if now - last_weather >= weather_interval:
            city = 'auto'
            if assistant_ref:
                city = assistant_ref.config.get('plugins.weather.default_city', 'auto')
            weather = _get_weather(city)
            if weather:
                socketio.emit('weather_update', {'data': weather})
            last_weather = now

        # --- News (every 10 min) ---
        if now - last_news >= news_interval:
            entries = _get_news()
            if entries:
                socketio.emit('news_update', {'entries': entries})
            last_news = now

        time.sleep(2)

def trading_log_thread():
    """Tails the trading log and emits lines via SocketIO."""
    log_path = '/home/samson/argentIA/data/logs/trading.log'
    if not os.path.exists(log_path):
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        with open(log_path, 'w') as f:
            f.write('[SYSTEM] Supervision démarrée\n')
            
    with open(log_path, 'r') as f:
        # Go to the end of file
        f.seek(0, os.SEEK_END)
        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue
            socketio.emit('trading_log', {'data': line.strip()})

def tunnel_watcher_thread():
    """Watches data/tunnel_url.txt and emits changes via SocketIO."""
    tunnel_path = '/home/samson/argentIA/data/tunnel_url.txt'
    last_url = ""
    while True:
        if os.path.exists(tunnel_path):
            try:
                with open(tunnel_path, 'rb') as f:
                    raw = f.read().decode('utf-8', errors='ignore').replace('\x00', '')
                    lines = [l.strip() for l in raw.splitlines() if l.strip().startswith('https://')]
                    if lines:
                        url = lines[-1]
                        if url != last_url:
                            socketio.emit('tunnel_update', {'url': url})
                            last_url = url
            except: pass
        time.sleep(5)

def start_server(assistant_instance=None, port=5000):
    global assistant_ref
    assistant_ref = assistant_instance

    # Start monitoring thread
    threading.Thread(target=monitoring_thread, daemon=True).start()
    # Start trading log stream
    threading.Thread(target=trading_log_thread, daemon=True).start()
    # Start tunnel watcher
    threading.Thread(target=tunnel_watcher_thread, daemon=True).start()

    print(f"🚀 Serveur Flask démarré sur le port {port}")
    try:
        socketio.run(app, host='0.0.0.0', port=port, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
    except Exception as e:
        print(f"❌ Erreur critique serveur Web: {e}")

# --- Remote Desktop Functions ---

def remote_view_thread():
    """Captures screen and emits via SocketIO."""
    global remote_view_active
    logger.info("📡 Remote View thread started")
    
    # Try initializing mss once
    sct = None
    try:
        sct = mss.mss()
    except Exception as e:
        logger.error(f"Failed to initialize mss: {e}")

    while remote_view_active:
        try:
            img = None
            if sct:
                try:
                    monitor = sct.monitors[1]
                    sct_img = sct.grab(monitor)
                    img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                except Exception as e:
                    logger.warning(f"mss grab failed: {e}. Falling back to pyautogui.")
                    sct = None # Switch to fallback permanently for this session

            if not img:
                # Fallback to pyautogui (slower but might work if auth is correct)
                try:
                    import pyautogui
                    img = pyautogui.screenshot()
                except Exception as e:
                    logger.error(f"pyautogui screenshot failed: {e}")
                    # If all fails, emit a "failed" message
                    socketio.emit('remote_error', {'message': 'Capture impossible (Wayland/Security).'})
                    time.sleep(5)
                    continue

            if img:
                # Resize if too large
                if img.width > 1280:
                    img.thumbnail((1280, 720))

                # Compress to JPEG
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality=50)
                img_str = base64.b64encode(buffer.getvalue()).decode('utf-8')

                socketio.emit('remote_frame', {'image': img_str})
                time.sleep(0.15) # Slightly slower for stability
        except Exception as e:
            logger.error(f"Remote view loop error: {e}")
            time.sleep(1)
    
    if sct:
        sct.close()

@socketio.on('remote_control_start')
def handle_remote_start(data):
    global remote_view_active
    logger.info("📡 Remote Control Start requested")
    with remote_view_lock:
        if not remote_view_active:
            remote_view_active = True
            threading.Thread(target=remote_view_thread, daemon=True).start()

@socketio.on('remote_control_stop')
def handle_remote_stop(data):
    global remote_view_active
    logger.info("📡 Remote Control Stop requested")
    remote_view_active = False

@socketio.on('remote_mouse_click')
def handle_remote_click(data):
    """Handle mouse click from web UI.
    data: {x_percent: 0-1, y_percent: 0-1, button: 'left'}
    """
    try:
        w, h = platform_manager.get_screen_size()
        x = int(data.get('x_percent', 0) * w)
        y = int(data.get('y_percent', 0) * h)
        platform_manager.click_at(x, y)
    except Exception as e:
        logger.error(f"Remote click error: {e}")

@socketio.on('remote_key_press')
def handle_remote_key(data):
    """Handle keyboard input."""
    key = data.get('key')
    if key:
        platform_manager.press_key(key)
