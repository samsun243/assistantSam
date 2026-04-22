"""
Command Executor Module.
Handles secure execution of system commands with validation and confirmation.
"""

import os
import subprocess
import threading
from typing import Dict, Optional, Callable, Tuple
from shlex import quote
import time
from utils.config_validator import validate_commands, infer_command


class CommandExecutor:
    """Executes commands with security validation."""
    
    def __init__(self, commands: Dict[str, str], config_manager,
                 tts_callback: Optional[Callable] = None,
                 confirmation_callback: Optional[Callable] = None,
                 plugin_manager = None,
                 brain = None):
        """
        Initialize the command executor.
        
        Args:
            commands: Dictionary of command templates
            config_manager: Configuration manager instance
            tts_callback: Callback for text-to-speech
            confirmation_callback: Callback to get user confirmation
            plugin_manager: Optional PluginManager instance
        """
        self.commands = commands
        self.config = config_manager
        self.tts_callback = tts_callback
        self.confirmation_callback = confirmation_callback
        self.plugin_manager = plugin_manager
        self.brain = brain
        
        # Command history
        self.history = []
        
        # Pending confirmation
        self.pending_command = None
        self.waiting_for_confirmation = False
        # Run a quick validation of commands and print issues
        try:
            is_valid, issues = validate_commands(self.commands, self.config.security_config)
            if not is_valid:
                print("⚠️  Commandes: problèmes détectés dans config/commandes.json:")
                for it in issues:
                    print("  - ", it)
        except Exception as e:
            print(f"⚠️  Échec validation commandes: {e}")
    
    def execute(self, phrase: str) -> bool:
        """
        Execute a command based on the recognized phrase.
        
        Args:
            phrase: Recognized speech text
            
        Returns:
            True if command was executed, False otherwise
        """
        phrase = phrase.lower().strip()
        
        # Check if we're waiting for confirmation
        if self.waiting_for_confirmation:
            return self._handle_confirmation(phrase)
            
        # 1. Try Plugin Commands
        if self.plugin_manager:
            plugin_commands = self.plugin_manager.get_all_commands()
            for template, (plugin_name, action) in plugin_commands.items():
                result = self._match_template(phrase, template)
                if result:
                    matched, arg = result
                    print(f"🧩 Plugin Command Match: {plugin_name} -> {action} ({arg})")
                    return self.plugin_manager.execute_command(phrase, plugin_name, action, arg)
        
        # 2. Try Config Commands (Legacy)
        for template, action in self.commands.items():
            result = self._match_template(phrase, template)
            if result:
                matched, arg = result
                return self._execute_command(phrase, template, action, arg)
        
        # No command found
        # Try to infer a command as a fallback
        try:
            suggestion = infer_command(phrase, self.commands)
            # if nothing from heuristics and AI fallback is enabled, try the model
            if not suggestion and self.config.get('security.use_ai_fallback', False):
                try:
                    from utils.ai_fallback import suggest_command as ai_suggest
                    model = self.config.get('security.ai_model')
                    ai_sugg = ai_suggest(phrase, self.commands, model)
                    if ai_sugg:
                        suggestion = ai_sugg
                        # mark that it came from AI for logging
                        print(f"🤖 IA suggère: {suggestion}")
                except Exception:
                    # if ai_suggest unavailable or fails, ignore
                    pass

            if suggestion:
                templ, action = suggestion
                # If configured, execute inferred command automatically
                auto_exec = self.config.get('security.auto_execute_inferred_commands', False)
                if auto_exec:
                    # Notify UI that we're inferring a command
                    try:
                        from web.app import notify
                        notify(f"Inférence: '{phrase}' → exécution de '{action}'", 'info')
                    except Exception:
                        pass
                    # Run immediately and mark history
                    success = self._run_command(phrase, templ, action, "")
                    # Execution already recorded by _run_command; add inferred flag if not present
                    # (simpler: append another entry)
                    self._add_to_history(phrase, action, success, 0, inferred=True)
                    return success
                # Otherwise ask for confirmation
                self.pending_command = (phrase, templ, action, "")
                self.waiting_for_confirmation = True
                self._speak(f"Je propose d'exécuter: {action}. Confirmes-tu ? Dis oui ou non.")
                return True
        except Exception:
            pass

        return False
    
    def _match_template(self, phrase: str, template: str) -> Optional[Tuple[bool, str]]:
        """
        Match phrase against command template.
        
        Returns:
            (True, argument) if matched, None otherwise
        """
        template = template.lower()
        
        if "*" in template:
            # Template with wildcard
            parts = template.split("*")
            prefix = parts[0].strip()
            suffix = parts[1].strip() if len(parts) > 1 else ""
            
            if phrase.startswith(prefix):
                if suffix:
                    if phrase.endswith(suffix):
                        arg = phrase[len(prefix):-len(suffix)].strip()
                        return (True, arg)
                else:
                    arg = phrase[len(prefix):].strip()
                    return (True, arg)
        else:
            # Exact match
            if phrase == template:
                return (True, "")
        
        return None
    
    def _execute_command(self, phrase: str, template: str, action: str, arg: str) -> bool:
        """Execute a matched command."""
        # Check if command is allowed
        if not self.config.is_command_allowed(action):
            self._speak("Cette commande n'est pas autorisée.")
            return False
        
        # Check if command requires confirmation
        if self.config.is_command_critical(phrase):
            self.pending_command = (phrase, template, action, arg)
            self.waiting_for_confirmation = True
            self._speak(f"Attention ! Commande critique : {phrase}. Confirmes-tu ? Dis oui ou non.")
            return True
        
        # Execute command
        return self._run_command(phrase, template, action, arg)
    
    def _handle_confirmation(self, phrase: str) -> bool:
        """Handle confirmation response."""
        self.waiting_for_confirmation = False
        
        if phrase in ["oui", "yes", "confirme", "ok", "d'accord"]:
            self._speak("Confirmation reçue. J'exécute la commande.")
            phrase, template, action, arg = self.pending_command
            self.pending_command = None
            return self._run_command(phrase, template, action, arg)
        else:
            self._speak("Commande annulée.")
            self.pending_command = None
            return False
    
    def _run_command(self, phrase: str, template: str, action: str, arg: str) -> bool:
        """Run the actual command."""
        try:
            start_time = time.time()
            
            # Handle special actions
            if action == "TYPE_PWD":
                self._speak("Je saisis ton mot de passe")
                self._type_text(arg)
                success = True
            elif action == "TYPE_TEXT":
                self._speak("J'écris ton texte")
                self._type_text(arg)
                success = True
            elif action == "CHAT":
                if self.brain:
                    # On ne dit pas "Je réfléchis" pour être plus naturel
                    # self._speak("Réflexion en cours...")
                    response = self.brain.think_and_answer(arg)
                    self._speak(response)
                    success = True
                else:
                    self._speak("Mon module de réflexion n'est pas prêt.")
                    success = False
            else:
                # Format command with argument
                if arg and "{0}" in action:
                    cmd = action.format(quote(arg))
                else:
                    cmd = action
                
                self._speak(f"OK, j'exécute : {phrase}")
                
                # Execute command
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=self.config.get('security.command_timeout', 30)
                )
                
                success = result.returncode == 0
                
                if not success and result.stderr:
                    print(f"❌ Command error: {result.stderr}")
            
            # Record in history
            execution_time = time.time() - start_time
            self._add_to_history(phrase, action, success, execution_time)
            
            return success
            
        except subprocess.TimeoutExpired:
            self._speak("La commande a pris trop de temps.")
            self._add_to_history(phrase, action, False, 0)
            return False
        except Exception as e:
            self._speak(f"Erreur lors de l'exécution : {str(e)}")
            print(f"❌ Execution error: {e}")
            self._add_to_history(phrase, action, False, 0)
            return False
    
    def _type_text(self, text: str):
        """Type text character by character using xdotool."""
        for char in text:
            if char == ' ':
                os.system("xdotool key space")
            elif char == '\n':
                os.system("xdotool key Return")
            else:
                os.system(f"xdotool type {quote(char)}")
    
    def _speak(self, text: str):
        """Speak text using TTS callback."""
        if self.tts_callback:
            self.tts_callback(text)
        else:
            print(f"🗣️  {text}")
    
    def _add_to_history(self, phrase: str, command: str, success: bool, execution_time: float, inferred: bool = False):
        """Add command to history.

        The ``inferred`` flag marks entries that originated from the
        automatic/fallback inference logic. This allows the web UI to
        display a specialised log.
        """
        entry = {
            'timestamp': time.time(),
            'phrase': phrase,
            'command': command,
            'success': success,
            'execution_time': execution_time,
            'inferred': inferred
        }
        self.history.append(entry)
        
        # Keep only last 100 commands
        if len(self.history) > 100:
            self.history = self.history[-100:]
    
    def get_history(self, limit: int = 10):
        """Get recent command history."""
        return self.history[-limit:]
    
    def clear_history(self):
        """Clear command history."""
        self.history = []
