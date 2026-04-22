"""
Security Plugin.
Handles session locking and webcam snapshots.
"""

import os
import cv2
from pathlib import Path
from core.platform_manager import PlatformManager
from .base_plugin import BasePlugin

class SecurityPlugin(BasePlugin):
    """Plugin for security and surveillance."""

    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback)
        self.platform = PlatformManager()
        self.snapshots_dir = Path("data/snapshots")
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)

    def get_commands(self):
        return {
            "verrouille la session": "LOCK",
            "verrouille tout": "LOCK",
            "prends une photo": "SNAPSHOT",
            "capture webcam": "SNAPSHOT",
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "LOCK":
            return self._lock()
        elif action == "SNAPSHOT":
            return self._snapshot()
        return False

    def _lock(self) -> bool:
        self.speak("Verrouillage de la session.")
        self.platform.lock_screen()
        return True

    def _snapshot(self) -> bool:
        import subprocess
        import time
        filename = f"snapshot_{int(time.time())}.jpg"
        filepath = self.snapshots_dir / filename

        # Try ffmpeg first as it's often more reliable in headless/constrained envs
        try:
            # -y: overwrite
            # -f v4l2: use video4linux2
            # -i /dev/video0: input device
            # -frames:v 1: capture 1 frame
            cmd = ["ffmpeg", "-y", "-f", "v4l2", "-video_size", "640x480", "-i", "/dev/video0", "-frames:v", 1, str(filepath)]
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            if result.returncode == 0:
                self._notify_snapshot(filename)
                return True
        except Exception as e:
            print(f"⚠️ ffmpeg snapshot failed: {e}")

        # Fallback to OpenCV if available
        try:
            import cv2
            cam = cv2.VideoCapture(0)
            ret, frame = cam.read()
            if ret:
                cv2.imwrite(str(filepath), frame)
                cam.release()
                self._notify_snapshot(filename)
                return True
            cam.release()
        except ImportError:
            pass
        except Exception as e:
            print(f"❌ OpenCV snapshot error: {e}")

        self.speak("Impossible de capturer une image de la webcam.")
        return False

    def _notify_snapshot(self, filename: str):
        msg = f"Photo prise et enregistrée dans {filename}"
        print(f"📸 {msg}")
        try:
            from web.app import socketio
            socketio.emit('log', {'data': f'📸 {msg}'})
            socketio.emit('snapshot_captured', {'timestamp': int(time.time())})
        except:
            pass
        self.speak("Photo prise.")

    def get_help(self):
        return "Plugin Sécurité: verrouille la session, prends une photo"
