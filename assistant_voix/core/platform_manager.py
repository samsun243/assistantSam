import os
import sys
import time
import shlex
import platform
import subprocess

try:
    # Try importing pyautogui but catch DisplayConnectionError for headless envs
    import pyautogui
    # Check if we can connect to display (linux specific check often needed)
    if platform.system().lower() == 'linux':
        # Trigger an early check or just assume it might fail later if no display
        pass
    PYAUTOGUI_AVAILABLE = True
except (ImportError, Exception): # Catching Exception to catch Xlib.error.DisplayConnectionError which might be raised on import
    # print("DEBUG: PyAutoGUI not available (headless or missing dependency)")
    PYAUTOGUI_AVAILABLE = False

try:
    import screen_brightness_control as sbc
    SBC_AVAILABLE = True
except ImportError:
    SBC_AVAILABLE = False

try:
    # pycaw for Windows volume control
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYAUDIO_WINDOWS = True
except Exception:
    PYAUDIO_WINDOWS = False

class PlatformManager:
    """Handles cross-platform system commands."""

    def __init__(self):
        self.os_name = platform.system().lower()
        self.os_override = None
        self.is_linux = self.os_name == 'linux'
        self.is_windows = self.os_name == 'windows'
        self.is_mac = self.os_name == 'darwin'
        
        # Disable pyautogui fail-safe to prevent accidental interruptions roughly
        if PYAUTOGUI_AVAILABLE:
            pyautogui.FAILSAFE = False

    # --- Media Control ---
    def media_play_pause(self):
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('playpause')
                return True
            except:
                pass
        if self.is_linux:
            return self._run_cmd(["playerctl", "play-pause"])
        return False

    def media_next(self):
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('nexttrack')
                return True
            except:
                pass
        if self.is_linux:
            return self._run_cmd(["playerctl", "next"])
        return False

    def media_previous(self):
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('prevtrack')
                return True
            except:
                pass
        if self.is_linux:
            return self._run_cmd(["playerctl", "previous"])
        return False
            
    def media_stop(self):
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('stop')
                return True
            except:
                pass
        if self.is_linux:
            return self._run_cmd(["playerctl", "stop"])
        return False

    # --- Volume Control ---
    def volume_up(self):
        if self.is_windows and PYAUDIO_WINDOWS:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                current = volume.GetMasterVolumeLevelScalar()
                volume.SetMasterVolumeLevelScalar(min(current + 0.05, 1.0), None)
                return True
            except Exception:
                pass
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('volumeup')
                return True
            except:
                pass
        elif self.is_linux:
            return self._run_cmd(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"])

    def volume_down(self):
        if self.is_windows and PYAUDIO_WINDOWS:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                current = volume.GetMasterVolumeLevelScalar()
                volume.SetMasterVolumeLevelScalar(max(current - 0.05, 0.0), None)
                return True
            except Exception:
                pass
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('volumedown')
                return True
            except:
                pass
        elif self.is_linux:
            return self._run_cmd(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"])
            
    def volume_mute(self):
        if self.is_windows and PYAUDIO_WINDOWS:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                muted = volume.GetMute()
                volume.SetMute(not muted, None)
                return True
            except Exception:
                pass
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press('volumemute')
                return True
            except:
                pass
        elif self.is_linux:
            return self._run_cmd(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"])

    def set_volume(self, percentage: int):
        import shutil
        if self.is_linux:
            return self._run_cmd(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percentage}%"])
        elif self.is_windows:
            # Use pycaw if available for precise control
            if PYAUDIO_WINDOWS:
                try:
                    devices = AudioUtilities.GetSpeakers()
                    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume = cast(interface, POINTER(IAudioEndpointVolume))
                    value = max(0.0, min(1.0, percentage / 100.0))
                    volume.SetMasterVolumeLevelScalar(value, None)
                    return True
                except Exception:
                    pass
            # Try nircmd if present
            if shutil.which('nircmd'):
                try:
                    # nircmd expects 0-65535
                    value = int(percentage / 100.0 * 65535)
                    return self._run_cmd(["nircmd", "setsysvolume", str(value)])
                except:
                    return False
            return False
        elif self.is_mac:
            return self._run_cmd(["osascript", "-e", f"set volume output volume {percentage}"])

    def set_os_override(self, override: str):
        """Force the effective OS used by the manager (for web UI selection).
        Accepts 'linux', 'windows', 'macos' (or 'mac').
        """
        if not override:
            self.os_override = None
            self.os_name = platform.system().lower()
        else:
            norm = override.lower()
            if norm in ('macos', 'mac', 'darwin'):
                self.os_override = 'darwin'
                self.os_name = 'darwin'
            elif norm in ('windows', 'win'):
                self.os_override = 'windows'
                self.os_name = 'windows'
            else:
                self.os_override = 'linux'
                self.os_name = 'linux'

        self.is_linux = self.os_name == 'linux'
        self.is_windows = self.os_name == 'windows'
        self.is_mac = self.os_name == 'darwin'

    # --- Power & Brightness ---
    def brightness_up(self):
        if SBC_AVAILABLE:
            try:
                current = sbc.get_brightness()
                sbc.set_brightness(min(current[0] + 10, 100))
            except:
                pass
        elif self.is_linux:
            self._run_cmd(["brightnessctl", "set", "+10%"])

    def brightness_down(self):
        if SBC_AVAILABLE:
            try:
                current = sbc.get_brightness()
                sbc.set_brightness(max(current[0] - 10, 0))
            except:
                pass
        elif self.is_linux:
            self._run_cmd(["brightnessctl", "set", "10%-"])
            
    def set_brightness(self, percentage: int):
        if SBC_AVAILABLE:
            try:
                sbc.set_brightness(percentage)
            except:
                pass
        elif self.is_linux:
            self._run_cmd(["brightnessctl", "set", f"{percentage}%"])

    def lock_screen(self):
        if self.is_windows:
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        elif self.is_mac:
            self._run_cmd(["pmset", "displaysleepnow"])
        elif self.is_linux:
            self._run_cmd(["xdg-screensaver", "lock"])

    def suspend(self):
        if self.is_windows:
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"])
        elif self.is_linux:
            self._run_cmd(["systemctl", "suspend"])

    # --- System & Windows ---
    def open_app(self, app_name: str):
        if self.is_windows:
            subprocess.Popen(["start", app_name], shell=True)
        elif self.is_mac:
            subprocess.run(["open", "-a", app_name])
        elif self.is_linux:
            subprocess.Popen([f"xdg-open {app_name} &"], shell=True)

    def close_window(self):
        if PYAUTOGUI_AVAILABLE:
            if self.is_mac:
                pyautogui.hotkey('command', 'w')
            else:
                pyautogui.hotkey('alt', 'f4')

    def minimize_window(self):
        if PYAUTOGUI_AVAILABLE:
            if self.is_windows:
                pyautogui.hotkey('win', 'down')
            elif self.is_mac:
                pyautogui.hotkey('command', 'm')
            elif self.is_linux:
                pyautogui.hotkey('alt', 'space')
                pyautogui.press('n')

    def screenshot(self):
        if PYAUTOGUI_AVAILABLE:
            import time
            timestamp = int(time.time())
            # For now just trigger OS screenshot shortcut or use tool
            if self.is_windows:
                pyautogui.hotkey('win', 'printscreen')
            elif self.is_mac:
                pyautogui.hotkey('command', 'shift', '3')
            elif self.is_linux:
                # Try tools
                import shutil
                if shutil.which('scrot'):
                    subprocess.run(["scrot", f"~/screenshot_{timestamp}.png"])
                elif shutil.which('import'): # ImageMagick
                    subprocess.run(["import", "-window", "root", f"{os.path.expanduser('~')}/screenshot_{timestamp}.png"])
                else:
                    pyautogui.press('printscreen')
        elif self.is_linux:
            import time
            import shutil
            timestamp = int(time.time())
            if shutil.which('import'):
                subprocess.run(["import", "-window", "root", f"{os.path.expanduser('~')}/screenshot_{timestamp}.png"])
            elif shutil.which('scrot'):
                subprocess.run(["scrot", f"~/screenshot_{timestamp}.png"])

    # --- Keyboard Shortcuts ---
    def copy(self):
        self._ctrl_key('c')

    def paste(self):
        self._ctrl_key('v')

    def cut(self):
        self._ctrl_key('x')

    def select_all(self):
        self._ctrl_key('a')
        
    def _ctrl_key(self, key):
        if PYAUTOGUI_AVAILABLE:
            mod = 'command' if self.is_mac else 'ctrl'
            pyautogui.hotkey(mod, key)

    # --- Keyboard & Typing ---
    def type_text(self, text: str):
        """Simulate typing text. Uses ydotool on Linux Wayland."""
        if self.is_linux:
            # Check for ydotool (Wayland compatible)
            import shutil
            if shutil.which('ydotool'):
                try:
                    # Clear some common issues with ydotool and special characters
                    safe_text = shlex.quote(text)
                    self._run_cmd(["ydotool", "type", text])
                    return True
                except Exception as e:
                    print(f"⚠️ ydotool error: {e}")
            
            # Fallback to xdotool if available
            if shutil.which('xdotool'):
                self._run_cmd(["xdotool", "type", text])
                return True

        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.write(text, interval=0.01)
                return True
            except:
                pass
        return False

    def press_key(self, key: str):
        """Simulate a single key press."""
        if self.is_linux:
            import shutil
            if shutil.which('ydotool'):
                # Mapping simple keys for ydotool key codes
                key_map = {
                    'enter': "28",
                    'space': "57",
                    'up': "103",
                    'down': "108",
                    'left': "105",
                    'right': "106",
                    'tab': "15",
                    'backspace': "14",
                    'esc': "1"
                }
                k = key.lower()
                if k in key_map:
                    code = key_map[k]
                    self._run_cmd(["ydotool", "key", f"{code}:1", f"{code}:0"])
                    return True
        
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.press(key)
                return True
            except:
                pass
        return False

    def scroll(self, amount: int):
        """Scroll up or down. Positive for up, negative for down."""
        if self.is_linux:
            import shutil
            if shutil.which('ydotool'):
                # ydotool mouse wheel: 0 1 for up, 0 -1 for down
                direction = 1 if amount > 0 else -1
                for _ in range(abs(amount)):
                    self._run_cmd(["ydotool", "click", "0xC1"]) # Mouse wheel up
                    time.sleep(0.05)
                return True
        
        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.scroll(amount * 10)
                return True
            except:
                pass
        return False

    def scroll_up(self, amount=5):
        return self.scroll(amount)

    def scroll_down(self, amount=5):
        return self.scroll(-amount)

    # --- Clipboard ---
    def read_clipboard(self) -> str:
        if self.is_linux:
            try:
                # Try xclip first
                result = subprocess.run(
                    ["xclip", "-o", "-selection", "clipboard"],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    return result.stdout
            except:
                pass
        
        # Fallback to pure python cross-platform clipboard if variable available
        # But we don't have a cross-platform clipboard lib in requirements yet (like pyperclip)
        # So we stick to OS specific for now or basic generic hooks
        return ""

    def write_clipboard(self, text: str):
        if self.is_linux:
            try:
                process = subprocess.Popen(
                    ["xclip", "-selection", "clipboard"],
                    stdin=subprocess.PIPE,
                    timeout=2
                )
                process.communicate(input=text.encode())
            except:
                pass
    
    def clear_clipboard(self):
        self.write_clipboard("")

    # --- Advanced Window Management ---
    def switch_window(self, reverse=False):
        if PYAUTOGUI_AVAILABLE:
            if self.is_windows or self.is_linux:
                keys = ['alt', 'shift', 'tab'] if reverse else ['alt', 'tab']
                pyautogui.hotkey(*keys)
            elif self.is_mac:
                keys = ['command', 'shift', 'tab'] if reverse else ['command', 'tab']
                pyautogui.hotkey(*keys)

    def switch_desktop(self, direction: int):
        if self.is_linux:
             try:
                # Linux specific (xdotool)
                result = subprocess.run(["xdotool", "get_desktop"], capture_output=True, text=True)
                if result.returncode == 0:
                    current = int(result.stdout.strip())
                    new_desktop = max(0, current + direction)
                    subprocess.run(["xdotool", "set_desktop", str(new_desktop)])
             except:
                 pass
        elif self.is_windows:
            if PYAUTOGUI_AVAILABLE:
                key = 'right' if direction > 0 else 'left'
                pyautogui.hotkey('ctrl', 'win', key)
        elif self.is_mac:
            if PYAUTOGUI_AVAILABLE:
                key = 'right' if direction > 0 else 'left'
                pyautogui.hotkey('ctrl', key)
                
    def goto_desktop(self, desktop_num: int):
        if self.is_linux:
            try:
                subprocess.run(["xdotool", "set_desktop", str(desktop_num)])
            except:
                pass

    def move_window(self, position):
        # Initial implementation with shortcuts
        if self.is_windows and PYAUTOGUI_AVAILABLE:
            key_map = {
                'left': 'left',
                'right': 'right',
                'top': 'up',
                'bottom': 'down' # Minimize usually
            }
            if position in key_map:
                pyautogui.hotkey('win', key_map[position])
        elif self.is_linux:
            # Need xdotool/wmctrl logic
            pass

    def toggle_fullscreen(self):
        if PYAUTOGUI_AVAILABLE:
            pyautogui.press('f11')
    
    def maximize_window(self):
        if self.is_windows and PYAUTOGUI_AVAILABLE:
             pyautogui.hotkey('win', 'up')
        elif self.is_linux and PYAUTOGUI_AVAILABLE:
             pyautogui.hotkey('alt', 'f10') # Common shortcut

    def get_screen_size(self):
        """Get the current screen resolution."""
        if PYAUTOGUI_AVAILABLE:
            try:
                return pyautogui.size()
            except:
                pass
        return (1920, 1080) # Default fallback

    def click_at(self, x, y):
        """Move mouse to (x, y) and perform a click."""
        if self.is_linux:
            import shutil
            if shutil.which('ydotool'):
                # ydotool needs move first then click
                # Warning: ydotool coordinates can be tricky, but let's try standard move
                self._run_cmd(["ydotool", "mousemove", str(x), str(y)])
                self._run_cmd(["ydotool", "click", "0xC0"])
                return True
            if shutil.which('xdotool'):
                self._run_cmd(["xdotool", "mousemove", str(x), str(y), "click", "1"])
                return True

        if PYAUTOGUI_AVAILABLE:
            try:
                pyautogui.click(x, y)
                return True
            except:
                pass
        return False

    def _run_cmd(self, cmd):
        try:
            subprocess.run(cmd, check=True, timeout=2)
            return True
        except:
            return False
