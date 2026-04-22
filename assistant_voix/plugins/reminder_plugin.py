"""
Reminders & Timers Plugin.
Handles time-based reminders and alarms with Web UI tracking.
"""

import threading
import time
import re
import uuid
from .base_plugin import BasePlugin

class RemindersPlugin(BasePlugin):
    """Plugin for reminders and timers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.active_timers = {}  # {id: {task, end_time, duration, timer_obj}}

    def get_commands(self):
        return {
            "rappelle-moi de * dans *": "SET_REMINDER",
            "minuteur de *": "SET_TIMER",
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "SET_REMINDER":
            match = re.search(r'(.+)\s+dans\s+(.+)', arg)
            if match:
                task = match.group(1).strip()
                duration_str = match.group(2).strip()
                seconds = self._parse_duration(duration_str)
                if seconds > 0:
                    self.add_timer(task, seconds)
                    return True
        elif action == "SET_TIMER":
            seconds = self._parse_duration(arg)
            if seconds > 0:
                self.add_timer("Minuteur", seconds)
                return True
            
        print("Désolé, je n'ai pas pu programmer le minuteur.")
        return False

    def _parse_duration(self, text: str) -> int:
        """Parse text like '5 minutes', '1 heure', '30 secondes'."""
        total_seconds = 0
        patterns = {
            r'(\d+)\s*sec': 1,
            r'(\d+)\s*min': 60,
            r'(\d+)\s*heure': 3600
        }
        for pattern, multiplier in patterns.items():
            match = re.search(pattern, text)
            if match:
                total_seconds += int(match.group(1)) * multiplier
        return total_seconds

    def add_timer(self, task: str, seconds: int) -> str:
        """API Helper to add a timer."""
        timer_id = str(uuid.uuid4())
        end_time = time.time() + seconds

        def _notify():
            msg = f"Rappel terminé : {task}"
            print(f"⏰ {msg}")
            # Play a local beep or voice if possible
            if hasattr(self, 'speak'):
                self.speak(msg)
            
            # Remove from tracking
            if timer_id in self.active_timers:
                del self.active_timers[timer_id]
                
            try:
                from web.app import socketio
                socketio.emit('reminder_alert', {'task': task, 'id': timer_id})
                socketio.emit('log', {'data': f'⏰ {msg}'})
            except Exception:
                pass

        timer_obj = threading.Timer(seconds, _notify)
        timer_obj.start()
        
        self.active_timers[timer_id] = {
            'id': timer_id,
            'task': task,
            'end_time': end_time,
            'duration': seconds,
            'timer_obj': timer_obj
        }
        
        m, s = divmod(seconds, 60)
        time_str = f"{m}m {s}s" if m > 0 else f"{s}s"
        print(f"✅ Minuteur activé : {task} dans {time_str}.")
        return timer_id

    def delete_timer(self, timer_id: str) -> bool:
        """API Helper to cancel a timer."""
        if timer_id in self.active_timers:
            self.active_timers[timer_id]['timer_obj'].cancel()
            del self.active_timers[timer_id]
            return True
        return False

    def get_active_timers(self):
        """API Helper to fetch timers for the Web UI."""
        now = time.time()
        results = []
        # Clean up any stale timers implicitly
        to_delete = []
        for tid, tdata in self.active_timers.items():
            remaining = int(tdata['end_time'] - now)
            if remaining <= 0:
                to_delete.append(tid)
            else:
                results.append({
                    'id': tid,
                    'task': tdata['task'],
                    'remaining': remaining,
                    'duration': tdata['duration']
                })
        
        for tid in to_delete:
            del self.active_timers[tid]
            
        # Sort by those finishing soonest
        return sorted(results, key=lambda x: x['remaining'])

    def get_help(self):
        return "Plugin Rappels: minuteur de 5 minutes / rappelle-moi de X dans Y minutes"
