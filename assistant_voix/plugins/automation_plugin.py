"""
Automation Plugin.
Handles mouse control, scrolling, and custom macros.
"""

import os
import subprocess
import json
from pathlib import Path
from .base_plugin import BasePlugin


class AutomationPlugin(BasePlugin):
    """Plugin for automation and macros."""
    
    def __init__(self, config, **kwargs):
        super().__init__(config, **kwargs)
        self.macros_file = Path("scripts/macros.json")
        self.macros = self._load_macros()
    
    def get_commands(self):
        """Get automation commands."""
        commands = {
            "clique": "CLICK",
            "double clique": "DOUBLE_CLICK",
            "clique droit": "RIGHT_CLICK",
            "scroll vers le haut": "SCROLL_UP",
            "scroll vers le bas": "SCROLL_DOWN",
            "déplace la souris": "MOVE_MOUSE",
        }
        
        # Add macro commands
        for macro_name in self.macros.keys():
            commands[f"exécute {macro_name}"] = f"MACRO:{macro_name}"
        
        return commands
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute automation command."""
        try:
            if action == "CLICK":
                return self._click()
            
            elif action == "DOUBLE_CLICK":
                return self._double_click()
            
            elif action == "RIGHT_CLICK":
                return self._right_click()
            
            elif action == "SCROLL_UP":
                return self._scroll(-5)
            
            elif action == "SCROLL_DOWN":
                return self._scroll(5)
            
            elif action == "MOVE_MOUSE":
                return self._move_mouse()
            
            elif action.startswith("MACRO:"):
                macro_name = action.split(":", 1)[1]
                return self._execute_macro(macro_name)
            
            return False
            
        except Exception as e:
            print(f"❌ Automation plugin error: {e}")
            return False
    
    def _click(self) -> bool:
        """Perform left click."""
        try:
            subprocess.run(
                ["xdotool", "click", "1"],
                check=True,
                timeout=1
            )
            print("🖱️  Clic gauche")
            return True
        except Exception as e:
            print(f"❌ Erreur clic: {e}")
            return False
    
    def _double_click(self) -> bool:
        """Perform double click."""
        try:
            subprocess.run(
                ["xdotool", "click", "--repeat", "2", "1"],
                check=True,
                timeout=1
            )
            print("🖱️  Double clic")
            return True
        except Exception as e:
            print(f"❌ Erreur double clic: {e}")
            return False
    
    def _right_click(self) -> bool:
        """Perform right click."""
        try:
            subprocess.run(
                ["xdotool", "click", "3"],
                check=True,
                timeout=1
            )
            print("🖱️  Clic droit")
            return True
        except Exception as e:
            print(f"❌ Erreur clic droit: {e}")
            return False
    
    def _scroll(self, amount: int) -> bool:
        """Scroll up or down."""
        try:
            button = "4" if amount < 0 else "5"  # 4 = up, 5 = down
            repeat = abs(amount)
            
            subprocess.run(
                ["xdotool", "click", "--repeat", str(repeat), button],
                check=True,
                timeout=1
            )
            direction = "haut" if amount < 0 else "bas"
            print(f"📜 Scroll vers le {direction}")
            return True
        except Exception as e:
            print(f"❌ Erreur scroll: {e}")
            return False
    
    def _move_mouse(self) -> bool:
        """Move mouse to center of screen."""
        try:
            # Get screen dimensions
            result = subprocess.run(
                ["xdotool", "getdisplaygeometry"],
                capture_output=True,
                text=True,
                timeout=1
            )
            
            if result.returncode == 0:
                width, height = map(int, result.stdout.strip().split())
                center_x, center_y = width // 2, height // 2
                
                subprocess.run(
                    ["xdotool", "mousemove", str(center_x), str(center_y)],
                    check=True,
                    timeout=1
                )
                print(f"🖱️  Souris déplacée au centre ({center_x}, {center_y})")
                return True
            return False
        except Exception as e:
            print(f"❌ Erreur déplacement: {e}")
            return False
    
    def _load_macros(self) -> dict:
        """Load macros from file."""
        try:
            if self.macros_file.exists():
                with open(self.macros_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️  Erreur chargement macros: {e}")
        return {}
    
    def _execute_macro(self, macro_name: str) -> bool:
        """Execute a macro."""
        try:
            if macro_name not in self.macros:
                print(f"⚠️  Macro '{macro_name}' non trouvée")
                return False
            
            commands = self.macros[macro_name]
            print(f"🤖 Exécution macro: {macro_name}")
            
            for cmd in commands:
                print(f"  → {cmd}")
                subprocess.run(cmd, shell=True, timeout=5)
            
            print("✅ Macro terminée")
            return True
        except Exception as e:
            print(f"❌ Erreur macro: {e}")
            return False
    
    def get_help(self):
        """Get help for automation plugin."""
        help_text = """
Plugin Automatisation - Commandes disponibles:
  • clique / double clique / clique droit - Contrôle souris
  • scroll vers le haut/bas - Défilement
  • déplace la souris - Centrer souris
"""
        if self.macros:
            help_text += "\nMacros disponibles:\n"
            for macro_name in self.macros.keys():
                help_text += f"  • exécute {macro_name}\n"
        
        return help_text
