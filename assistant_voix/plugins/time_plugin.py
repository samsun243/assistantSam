"""
Time Plugin.
Handles date and time related commands.
"""

import os
import subprocess
from datetime import datetime
from .base_plugin import BasePlugin


class TimePlugin(BasePlugin):
    """Plugin for time and date commands."""
    
    def get_commands(self):
        """Get time commands."""
        return {
            "quelle heure est-il": "SHOW_TIME",
            "affiche l'heure": "SHOW_TIME",
            "quelle est la date": "SHOW_DATE",
            "affiche la date": "SHOW_DATE",
            "quel jour sommes-nous": "SHOW_DAY",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute time command."""
        try:
            if action == "SHOW_TIME":
                now = datetime.now()
                time_str = now.strftime("%H:%M")
                print(f"🕐 Il est {time_str}")
                return True
            
            elif action == "SHOW_DATE":
                now = datetime.now()
                # French date format
                days = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
                months = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
                         'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
                
                day_name = days[now.weekday()]
                month_name = months[now.month - 1]
                date_str = f"{day_name} {now.day} {month_name} {now.year}"
                
                print(f"📅 Nous sommes le {date_str}")
                return True
            
            elif action == "SHOW_DAY":
                now = datetime.now()
                days = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
                day_name = days[now.weekday()]
                print(f"📅 Nous sommes {day_name}")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Time plugin error: {e}")
            return False
    
    def get_help(self):
        """Get help for time plugin."""
        return """
Plugin Temps - Commandes disponibles:
  • quelle heure est-il - Affiche l'heure actuelle
  • affiche l'heure - Affiche l'heure actuelle
  • quelle est la date - Affiche la date complète
  • affiche la date - Affiche la date complète
  • quel jour sommes-nous - Affiche le jour de la semaine
"""
