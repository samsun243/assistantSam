"""
Plugin Manager.
Handles loading, managing, and executing plugins.
"""

import importlib
import os
from pathlib import Path
from typing import Dict, List, Optional, Callable
from .base_plugin import BasePlugin
from utils.logger import get_logger

logger = get_logger()
village_logger = logger # Use the same logger for plugins


class PluginManager:
    """Manages voice assistant plugins."""
    
    def __init__(self, config, tts_callback: Optional[Callable] = None):
        """
        Initialize the plugin manager.
        
        Args:
            config: Configuration manager instance
            tts_callback: Optional callback for text-to-speech
        """
        self.config = config
        self.tts_callback = tts_callback
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_dir = Path(__file__).parent
    
    def load_plugins(self, plugin_names: Optional[List[str]] = None):
        """
        Load plugins.
        
        Args:
            plugin_names: List of plugin names to load (None = load all enabled)
        """
        if plugin_names is None:
            # Get enabled plugins from config, but also check available files
            plugin_names = self.config.get('plugins.enabled', [])
            
            # If nothing enabled, try to find all *_plugin.py files
            if not plugin_names:
                for f in self.plugin_dir.glob("*_plugin.py"):
                    name = f.stem.replace("_plugin", "")
                    if name != "base":
                        plugin_names.append(name)
        
        for plugin_name in plugin_names:
            try:
                self.load_plugin(plugin_name)
            except Exception as e:
                logger.error(f"Failed to load plugin '{plugin_name}': {e}")
    
    def load_plugin(self, plugin_name: str):
        """
        Load a single plugin.
        
        Args:
            plugin_name: Name of the plugin to load
        """
        # Convert plugin name to module name
        module_name = f"{plugin_name}_plugin"
        
        try:
            # Import the plugin module
            module = importlib.import_module(f".{module_name}", package="plugins")
            
            # Find the plugin class
            plugin_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, BasePlugin) and 
                    attr is not BasePlugin):
                    plugin_class = attr
                    break
            
            if plugin_class is None:
                raise ValueError(f"No plugin class found in {module_name}")
            
            # Instantiate the plugin with tts_callback
            plugin = plugin_class(self.config, tts_callback=self.tts_callback)
            plugin.initialize()
            
            self.plugins[plugin_name] = plugin
            logger.info(f"✅ Loaded plugin: {plugin_name}")
            
        except Exception as e:
            raise Exception(f"Error loading plugin '{plugin_name}': {e}")
    
    def unload_plugin(self, plugin_name: str):
        """
        Unload a plugin.
        
        Args:
            plugin_name: Name of the plugin to unload
        """
        if plugin_name in self.plugins:
            self.plugins[plugin_name].cleanup()
            del self.plugins[plugin_name]
            logger.info(f"🔌 Unloaded plugin: {plugin_name}")
    
    def get_all_commands(self) -> Dict[str, tuple]:
        """
        Get all commands from all enabled plugins.
        
        Returns:
            Dictionary mapping command phrases to (plugin_name, action) tuples
        """
        all_commands = {}
        
        for plugin_name, plugin in self.plugins.items():
            if plugin.is_enabled():
                commands = plugin.get_commands()
                for phrase, action in commands.items():
                    all_commands[phrase] = (plugin_name, action)
        
        return all_commands
    
    def execute_command(self, phrase: str, plugin_name: str, action: str, arg: str = "") -> bool:
        """
        Execute a command through a plugin.
        
        Args:
            phrase: The recognized phrase
            plugin_name: Name of the plugin to use
            action: The action to execute
            arg: Optional argument
            
        Returns:
            True if command was executed successfully
        """
        if plugin_name not in self.plugins:
            print(f"❌ Plugin not found: {plugin_name}")
            return False
        
        plugin = self.plugins[plugin_name]
        
        if not plugin.is_enabled():
            print(f"❌ Plugin disabled: {plugin_name}")
            return False
        
        try:
            return plugin.execute(phrase, action, arg)
        except Exception as e:
            logger.error(f"Plugin execution error: {e}")
            return False
    
    def list_plugins(self):
        """List all loaded plugins."""
        logger.info("🔌 Loaded plugins:")
        for name, plugin in self.plugins.items():
            status = "✅ Enabled" if plugin.is_enabled() else "❌ Disabled"
            logger.info(f"  - {name}: {status}")
    
    def get_plugin_help(self, plugin_name: str) -> Optional[str]:
        """Get help for a specific plugin."""
        if plugin_name in self.plugins:
            return self.plugins[plugin_name].get_help()
        return None
    
    def cleanup_all(self):
        """Cleanup all plugins."""
        for plugin in self.plugins.values():
            try:
                plugin.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up plugin: {e}")
