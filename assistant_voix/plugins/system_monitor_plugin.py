"""
System Monitor Plugin.
Gathers CPU, RAM, and Disk usage statistics.
"""

import psutil
from .base_plugin import BasePlugin

class SystemMonitorPlugin(BasePlugin):
    """Plugin to monitor system resources."""
    
    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback=tts_callback)
        self.enabled = True

    def get_stats(self):
        """Returns current system statistics."""
        try:
            return {
                'cpu': psutil.cpu_percent(interval=None),
                'ram': psutil.virtual_memory().percent,
                'disk': psutil.disk_usage('/').percent,
                'temp': self._get_temp()
            }
        except Exception as e:
            print(f"Error gathering stats: {e}")
            return {'cpu': 0, 'ram': 0, 'disk': 0, 'temp': 0}

    def _get_temp(self):
        """Attempts to get CPU temperature."""
        try:
            temps = psutil.sensors_temperatures()
            if not temps:
                return 0
            for name, entries in temps.items():
                if name in ['coretemp', 'cpu_thermal', 'k10temp']:
                    return entries[0].current
            return 0
        except:
            return 0

    def get_commands(self):
        """Monitoring doesn't have direct voice commands in this version."""
        return {}

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """No executable commands for this plugin."""
        return False
