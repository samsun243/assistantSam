"""
Base Plugin Class.
All plugins should inherit from this class.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Callable


class BasePlugin(ABC):
    """Base class for all voice assistant plugins."""
    
    def __init__(self, config: Any, tts_callback: Optional[Callable] = None):
        """
        Initialize the plugin.
        
        Args:
            config: Configuration manager instance
            tts_callback: Optional callback for text-to-speech
        """
        self.config = config
        self.tts_callback = tts_callback
        self.name = self.__class__.__name__
        self.enabled = True
    
    def speak(self, text: str):
        """Speak text using the assistant's TTS."""
        if self.tts_callback:
            self.tts_callback(text)
        else:
            print(f"🗣️  {text}")
    
    @abstractmethod
    def get_commands(self) -> Dict[str, str]:
        """
        Get the commands supported by this plugin.
        
        Returns:
            Dictionary mapping command phrases to actions
        """
        pass
    
    @abstractmethod
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """
        Execute a command.
        
        Args:
            phrase: The recognized phrase
            action: The action to execute
            arg: Optional argument extracted from the phrase
            
        Returns:
            True if command was executed successfully
        """
        pass
    
    def initialize(self):
        """Initialize the plugin (called when plugin is loaded)."""
        pass
    
    def cleanup(self):
        """Cleanup resources (called when plugin is unloaded)."""
        pass
    
    def get_help(self) -> str:
        """
        Get help text for this plugin.
        
        Returns:
            Help text describing the plugin's commands
        """
        return f"Plugin: {self.name}\nNo help available."
    
    def enable(self):
        """Enable the plugin."""
        self.enabled = True
    
    def disable(self):
        """Disable the plugin."""
        self.enabled = False
    
    def is_enabled(self) -> bool:
        """Check if plugin is enabled."""
        return self.enabled
