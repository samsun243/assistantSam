"""
Command Line Interface for the Voice Assistant.
"""

import sys
from typing import Optional

try:
    from colorama import Fore, Back, Style, init as colorama_init
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False


class CLI:
    """Command line interface for the voice assistant."""
    
    def __init__(self, use_colors: bool = True):
        """
        Initialize CLI.
        
        Args:
            use_colors: Whether to use colored output
        """
        self.use_colors = use_colors and COLORAMA_AVAILABLE
        
        if self.use_colors:
            colorama_init(autoreset=True)
    
    def print_header(self):
        """Print application header."""
        header = """
╔═══════════════════════════════════════════════════════╗
║                                                       ║
║          🎤  ASSISTANT VOCAL LINUX  🎤                ║
║                                                       ║
║              Version 2.0 - Refactorisé               ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝
"""
        if self.use_colors:
            print(Fore.CYAN + Style.BRIGHT + header)
        else:
            print(header)
    
    def print_info(self, message: str):
        """Print info message."""
        if self.use_colors:
            print(Fore.BLUE + "ℹ️  " + message)
        else:
            print(f"[INFO] {message}")
    
    def print_success(self, message: str):
        """Print success message."""
        if self.use_colors:
            print(Fore.GREEN + "✅ " + message)
        else:
            print(f"[SUCCESS] {message}")
    
    def print_warning(self, message: str):
        """Print warning message."""
        if self.use_colors:
            print(Fore.YELLOW + "⚠️  " + message)
        else:
            print(f"[WARNING] {message}")
    
    def print_error(self, message: str):
        """Print error message."""
        if self.use_colors:
            print(Fore.RED + "❌ " + message)
        else:
            print(f"[ERROR] {message}")
    
    def print_listening(self, is_active: bool = True):
        """Print listening status."""
        if is_active:
            if self.use_colors:
                print(Fore.GREEN + Style.BRIGHT + "🎧 ÉCOUTE EN COURS...")
            else:
                print("[LISTENING] Écoute en cours...")
        else:
            if self.use_colors:
                print(Fore.YELLOW + "💤 EN ATTENTE DU MOT DE RÉVEIL...")
            else:
                print("[WAITING] En attente du mot de réveil...")
    
    def print_recognized(self, text: str):
        """Print recognized speech."""
        # Clear partial line first
        print("\r" + " " * 80 + "\r", end="", flush=True)
        
        if self.use_colors:
            print(Fore.MAGENTA + f"🎧 Reconnu : " + Style.BRIGHT + text)
        else:
            print(f"[RECOGNIZED] {text}")
            
    def print_partial(self, text: str):
        """Print partial speech recognition result."""
        if not text:
            return
            
        if self.use_colors:
            print(f"\r" + Fore.YELLOW + f"👂 ... {text}", end="", flush=True)
        else:
            print(f"\r... {text}", end="", flush=True)
    
    def print_speaking(self, text: str):
        """Print TTS output."""
        if self.use_colors:
            print(Fore.CYAN + f"🗣️  " + text)
        else:
            print(f"[SPEAKING] {text}")
    
    def print_command(self, command: str, success: bool = True):
        """Print command execution status."""
        status = "✅" if success else "❌"
        color = Fore.GREEN if success else Fore.RED
        
        if self.use_colors:
            print(color + f"{status} Commande : {command}")
        else:
            status_text = "SUCCESS" if success else "FAILED"
            print(f"[{status_text}] {command}")
    
    def print_separator(self):
        """Print separator line."""
        if self.use_colors:
            print(Fore.WHITE + Style.DIM + "─" * 60)
        else:
            print("-" * 60)
    
    def show_help(self):
        """Show help message."""
        help_text = """
📖 AIDE - COMMANDES DISPONIBLES

Commandes Système & Fenêtres :
  • "ouvre [app]" / "ferme [app]" - Gestion applications
  • "fenêtre suivante/précédente" - Navigation fenêtres
  • "bureau suivant/précédent" - Bureaux virtuels
  • "copie" / "colle" / "capture écran" - Presse-papiers

Commandes Média & Volume :
  • "pause" / "lecture" / "suivante" - Contrôle média
  • "monte le volume" / "volume à 50%" - Contrôle volume

Commandes Édition de Texte :
  • "écris [texte]" - Dictée vocale
  • "nouvelle ligne" / "nouveau paragraphe"
  • "sélectionne tout" / "efface le mot"
  • "sauvegarde" / "annule"

Commandes Système :
  • "luminosité à 50%" / "verrouille l'écran"
  • "active le wifi" / "statut réseau"
  • "liste les processus" / "utilisation cpu"

Commandes Web & Temps :
  • "recherche [terme]" - Google
  • "quelle heure est-il" / "quelle date"

Commandes Générales :
  • "aide" - Affiche cette aide
  • "arrête" - Arrête l'assistant
  • "liste les plugins" - Liste les plugins
"""
        if self.use_colors:
            print(Fore.CYAN + help_text)
        else:
            print(help_text)
    
    def clear_screen(self):
        """Clear the terminal screen."""
        import os
        os.system('clear' if sys.platform != 'win32' else 'cls')
