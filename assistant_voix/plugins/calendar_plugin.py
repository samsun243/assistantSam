"""
Calendar Plugin
Handles scheduling, saving, and reading local events/reminders.
Stores data in data/calendar.json.
"""

import os
import json
from datetime import datetime
from .base_plugin import BasePlugin

class CalendarPlugin(BasePlugin):
    """Plugin for simple local calendar events."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.data_dir = 'data'
        self.calendar_file = os.path.join(self.data_dir, 'calendar.json')
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)
        if not os.path.exists(self.calendar_file):
            with open(self.calendar_file, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def _load_events(self):
        try:
            with open(self.calendar_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []

    def _save_events(self, events):
        try:
            with open(self.calendar_file, 'w', encoding='utf-8') as f:
                json.dump(events, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

    def get_commands(self):
        return {
            "mon programme": "READ_AGENDA",
            "programme du jour": "READ_AGENDA",
            "ajoute un rendez-vous": "ADD_EVENT",
        }

    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        if action == "READ_AGENDA":
            events = self._load_events()
            today = datetime.now().strftime("%Y-%m-%d")
            today_events = [e for e in events if e.get('date') == today]
            
            if not today_events:
                print("📅 Vous n'avez rien de prévu aujourd'hui.")
            else:
                print(f"📅 Programme du jour ({len(today_events)} événement(s)):")
                for e in today_events:
                    time_str = e.get('time', '')
                    title = e.get('title', 'Sans titre')
                    print(f"  - {time_str} : {title}")
            return True

        elif action == "ADD_EVENT":
            events = self._load_events()
            new_event = {
                'id': str(datetime.now().timestamp()),
                'date': datetime.now().strftime("%Y-%m-%d"),
                'time': "",
                'title': str(arg or "Nouvel événement").strip()
            }
            events.append(new_event)
            self._save_events(events)
            print(f"✅ Événement ajouté pour aujourd'hui : {new_event['title']}")
            return True

        return False

    def get_help(self):
        return "Plugin Calendrier : Gère un programme local (data/calendar.json)."

    def get_all_events(self):
        """API Helper for the Web UI to fetch all events."""
        events = self._load_events()
        # Sort by date then time
        return sorted(events, key=lambda x: (x.get('date', ''), x.get('time', '')))

    def add_event(self, date: str, time: str, title: str):
        """API Helper to add an event."""
        events = self._load_events()
        new_event = {
            'id': str(datetime.now().timestamp()),
            'date': date,
            'time': time,
            'title': title
        }
        events.append(new_event)
        return self._save_events(events)

    def delete_event(self, event_id: str):
        """API Helper to delete an event."""
        events = self._load_events()
        filtered = [e for e in events if str(e.get('id')) != str(event_id)]
        if len(filtered) != len(events):
            return self._save_events(filtered)
        return False
