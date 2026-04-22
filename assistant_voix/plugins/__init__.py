"""
Plugin system for the voice assistant.
"""

from .plugin_manager import PluginManager
from .base_plugin import BasePlugin

__all__ = ['PluginManager', 'BasePlugin']
