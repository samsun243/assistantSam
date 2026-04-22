#!/usr/bin/env python3
"""
Main Voice Assistant Application.
Orchestrates all components and manages the application lifecycle.
"""

import sys
import signal
import argparse
import threading
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core import ConfigManager, SpeechRecognizer, TextToSpeech, CommandExecutor
from core.brain import SamBrain
from core.supervision import SupervisionManager
from plugins import PluginManager
from ui.cli import CLI
from utils.logger import setup_logger


class VoiceAssistant:
    """Main voice assistant application."""
    
    def __init__(self, config_dir: str = None, use_gui: bool = False):
        """
        Initialize the voice assistant.
        
        Args:
            config_dir: Path to configuration directory
            use_gui: Whether to use GUI mode
        """
        # Load configuration
        self.config = ConfigManager(config_dir)
        
        # Setup logger
        self.logger = setup_logger(
            level=self.config.get('logging.level', 'INFO'),
            log_file=self.config.get('logging.file', 'data/logs/assistant.log'),
            max_bytes=self.config.get('logging.max_size_mb', 10) * 1024 * 1024,
            backup_count=self.config.get('logging.backup_count', 5)
        )
        
        # Initialize UI
        self.use_gui = use_gui
        if use_gui:
            from ui.gui import VoiceAssistantGUI
            self.gui = VoiceAssistantGUI(
                start_callback=self._start_assistant,
                stop_callback=self._stop_assistant
            )
            self.cli = None
        else:
            self.cli = CLI(use_colors=self.config.get('ui.color_output', True))
            self.gui = None
        
        # Initialize TTS
        tts_config = self.config.get('text_to_speech', {})
        self.tts = TextToSpeech(
            rate=tts_config.get('rate', 150),
            volume=tts_config.get('volume', 0.9),
            voice=tts_config.get('voice'),
            language=self.config.get('language', 'fr')
        )
        
        # Initialize plugin manager
        self.plugin_manager = PluginManager(self.config, tts_callback=self.tts.speak)
        
        # Load plugins immediately
        print("🔌 Chargement des plugins...")
        self.plugin_manager.load_plugins()

        # Initialize Sam's Brain (LLM)
        model_path = "model/Model_IA/mistral-7b-instruct-q4.gguf"
        self.brain = SamBrain(model_path, self.config)
        self.brain_loaded = False
        # Load brain in background to not block startup
        threading.Thread(target=self._load_brain_async, daemon=True).start()

        # Initialize command executor
        self.executor = CommandExecutor(
            commands=self.config.commands,
            config_manager=self.config,
            tts_callback=self.tts.speak,
            plugin_manager=self.plugin_manager,
            brain=self.brain
        )
        
        # Initialize speech recognizer
        self.recognizer = None
        
        # Initialize Supervision for Omega
        trading_log = "/home/samson/argentIA/data/logs/trading.log"
        self.supervision = SupervisionManager(
            log_path=trading_log,
            brain=self.brain,
            tts_callback=self.tts.speak,
            logger=self.logger
        )
        
        # State
        self.running = False
        self.startup_lock = threading.Lock()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info("Received shutdown signal")
        self.stop()
        sys.exit(0)
    
    def _speech_callback(self, text: str, is_wake_word: bool = False, is_partial: bool = False):
        """Handle recognized speech."""
        if is_partial:
            # Handle partial results (real-time feedback)
            if self.gui:
                self.gui.update_partial_transcript(text)
            elif self.cli:
                self.cli.print_partial(text)
            
            # Emit to Web UI (best effort)
            try:
                from web.app import socketio
                socketio.emit('log', {'data': f'... {text}'})
                socketio.emit('transcript', {'text': text, 'is_partial': True})
            except:
                pass
            return

        if is_wake_word:
            self.tts.speak("Que puis-je pour vous Samson ?")
            if self.gui:
                self.gui.set_listening(True)
            return
        
        # Log recognized text
        # self.logger.info(f"Recognized: {text}") # redundant with print_recognized
        
        if self.gui:
            self.gui.add_transcript(text, "🎧 ")
        elif self.cli:
            self.cli.print_recognized(text)
            
        # Emit to Web UI
        try:
            from web.app import socketio
            socketio.emit('log', {'data': f'🎧 {text}'})
            socketio.emit('transcript', {'text': text, 'is_partial': False})
        except:
            pass
        
        # Handle special commands
        if text.lower() in ["arrête", "stop", "quitte", "ferme"]:
            self.tts.speak("Au revoir !")
            self.stop()
            return
        
        if text.lower() in ["aide", "help"]:
            if self.cli:
                self.cli.show_help()
            self.tts.speak("J'ai affiché l'aide dans le terminal")
            return
        
        if "liste les plugins" in text.lower():
            self.plugin_manager.list_plugins()
            return
        
        # Execute command
        success = self.executor.execute(text)
        
        # If no command matched, let Sam's Brain think
        if not success:
            if self.brain_loaded:
                if self.gui: self.gui.add_transcript("Sam réfléchit...", "🧠 ")
                response = self.brain.think_and_answer(text)
                self.tts.speak(response)
                if self.gui: self.gui.add_transcript(response, "🤖 ")
                if self.cli: self.cli.print_success(f"Sam: {response}")
            else:
                self.tts.speak("Désolé Monsieur, mon cerveau est encore en cours d'initialisation.")
        
        if self.gui:
            status = "✅" if success else "❌"
            if success: # Only show status if it was a direct command
                self.gui.add_transcript(f"{status} Commande exécutée", "")

    def _load_brain_async(self):
        """Load the brain in a separate thread."""
        if self.brain.load_model():
            self.brain_loaded = True
            self.logger.info("🧠 Brain loaded successfully")
        else:
            self.logger.error("❌ Failed to load brain")
    
    def _start_assistant(self):
        """Start the assistant (used by GUI)."""
        self.start()
    
    def _stop_assistant(self):
        """Stop the assistant (used by GUI)."""
        self.stop()
    
    def start(self):
        """Start the voice assistant."""
        with self.startup_lock:
            if self.running and self.recognizer and self.recognizer.is_listening:
                self.logger.info("Voice Assistant already running. Ignoring start request.")
                return
            
            # Set running True immediately to prevent race conditions during Vosk load
            self.running = True
            self.logger.info("Starting voice assistant (Vosk initialization)...")
            self._emit_state(True)
        
        # Plugins loaded at init
        if self.cli:
            self.cli.print_header()
            self.cli.print_info("Initialisation de l'assistant vocal (chargement du modèle)...")
            self.cli.print_success(f"Plugins chargés : {len(self.plugin_manager.plugins)}")
        
        # Initialize speech recognizer
        try:
            sr_config = self.config.get('speech_recognition', {})
            self.recognizer = SpeechRecognizer(
                model_path=self.config.get('model_path'),
                sample_rate=sr_config.get('sample_rate', 16000),
                wake_word=self.config.get('wake_word'),
                callback=self._speech_callback
            )
            
            if self.cli:
                self.cli.print_success("Reconnaissance vocale initialisée")
                wake_word = self.config.get('wake_word')
                if wake_word:
                    self.cli.print_info(f"Mot de réveil : '{wake_word}'")
                self.cli.print_separator()
        
        except Exception as e:
            if self.cli:
                self.cli.print_error(f"Erreur d'initialisation : {e}")
            return
        
        # Start Supervision thread
        self.supervision.start()
        
        # Start listening
        self.tts.speak("Assistant vocal démarré. Je t'écoute.")
        
        try:
            self.logger.info("🎙️ Tentative d'ouverture du flux audio (Hardware check)...")
            self.recognizer.start()
            self.logger.info("✅ Flux audio ouvert avec succès")
        except KeyboardInterrupt:
            self.stop()
        except Exception as e:
            self.logger.error(f"Error during recognition: {e}")
            if self.cli:
                self.cli.print_error(f"Erreur : {e}")
            self.stop()
    
    def stop(self):
        """Stop the voice assistant."""
        if not self.running:
            return
        
        self.logger.info("Stopping voice assistant...")
        self.running = False
        self._emit_state(False)
        
        if self.recognizer:
            self.recognizer.stop()
            self.recognizer = None # Clear handle for next start
        
        if self.supervision:
            self.supervision.stop()
        
        if self.tts:
            self.tts.shutdown()
        
        if self.plugin_manager:
            self.plugin_manager.cleanup_all()
        
        if self.cli:
            self.cli.print_info("Assistant vocal arrêté")
        
        if self.gui:
            self.gui.close()
    
    def _emit_state(self, running: bool):
        """Emit assistant state via Socket.IO if web server is running."""
        try:
            from web.app import socketio
            socketio.emit('assistant_state', {'running': running})
        except:
            pass

    def handle_command(self, command_text: str):
        """Handle command from external source (like Web UI)."""
        self.logger.info(f"External command: {command_text}")
        if self.cli:
            self.cli.print_info(f"Commande Web : {command_text}")
            
        # Execute plugin or local command
        success = self.executor.execute(command_text)
        
        response = None
        # If no command matched, let Sam's Brain think (This makes it act like a real AI)
        if not success:
            if getattr(self, 'brain_loaded', False):
                try:
                    from web.app import socketio
                    socketio.emit('log', {'data': f'🧠 Sam réfléchit...'})
                except Exception:
                    pass
                response = self.brain.think_and_answer(command_text)
                self.tts.speak(response)
                if self.cli: self.cli.print_success(f"Sam: {response}")
                try:
                    from web.app import socketio
                    socketio.emit('log', {'data': f'🤖 Sam: {response}'})
                except Exception:
                    pass
        
        # Feedback to CLI/GUI
        if getattr(self, 'gui', None):
            status = "✅" if success else ("🤖" if response else "❌")
            if response:
                self.gui.add_transcript(response, "🤖 ")
            else:
                self.gui.add_transcript(f"{status} {command_text}", "")
            
        return True if response else success

    def run(self):
        """Run the voice assistant."""
        if self.gui:
            # GUI mode - run in GUI thread
            self.gui.run()
        else:
            # CLI mode - run directly
            self.start()

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Assistant Vocal Linux")
    parser.add_argument(
        '--mode',
        choices=['cli', 'gui'],
        default='cli',
        help='Interface mode (default: cli)'
    )
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Path to configuration directory'
    )
    parser.add_argument(
        '--web',
        action='store_true',
        help='Enable Web Interface (http://localhost:5000)'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug mode'
    )
    parser.add_argument(
        '--no-wake-word',
        action='store_true',
        help='Disable wake word (always listen)'
    )
    parser.add_argument(
        '--list-voices',
        action='store_true',
        help='List available TTS voices and exit'
    )
    
    args = parser.parse_args()

    # List voices and exit if requested
    if args.list_voices:
        try:
            from core.text_to_speech import TextToSpeech
            tts = TextToSpeech(silent_mode=True)
            tts.list_voices()
        except Exception as e:
            print(f"❌ Error listing voices: {e}")
        return
    
    # Create assistant
    assistant = VoiceAssistant(
        config_dir=args.config,
        use_gui=(args.mode == 'gui')
    )
    
    # Override config if needed
    if args.debug:
        assistant.config.set('logging.level', 'DEBUG')
    
    if args.no_wake_word:
        assistant.config.set('wake_word', None)
    
    # Start Web Interface if requested
    if args.web:
        import threading
        import webbrowser
        from web.app import start_server
        
        url = "http://localhost:5000"
        print(f"\n🌍 INTERFACE WEB DÉMARRÉE SUR : {url}")
        print(f"👉 CLIQUEZ ICI OU OUVREZ VOTRE NAVIGATEUR : {url}\n")
        
        # Start Flask in a separate thread
        web_thread = threading.Thread(
            target=start_server,
            kwargs={'assistant_instance': assistant, 'port': 5000},
            daemon=True
        )
        web_thread.start()
        
        # Try to open browser automatically
        try:
             threading.Timer(2.0, lambda: webbrowser.open(url)).start()
        except:
             pass
             
        # In web mode, we don't start the assistant automatically
        # We just keep the main thread alive to allow web control
        print("ℹ️  Mode Web actif: Assistant en attente de commande de démarrage via l'interface.")
        try:
            # Keep main thread alive
            from time import sleep
            while True:
                sleep(1)
        except KeyboardInterrupt:
            print("\n\nInterruption clavier détectée")
            assistant.stop()
            sys.exit(0)
        except Exception as e:
            print(f"Erreur fatale : {e}")
            assistant.stop()
            sys.exit(1)

    # CLI Manual Mode (default if no --web)
    try:
        assistant.run()
    except KeyboardInterrupt:
        print("\n\nInterruption clavier détectée")
        assistant.stop()
    except Exception as e:
        print(f"Erreur fatale : {e}")
        assistant.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
