"""
Configuration Manager for the Voice Assistant.
Handles loading and validation of configuration files.
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages configuration for the voice assistant."""
    
    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_dir: Path to configuration directory. Defaults to ./config
        """
        if config_dir is None:
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)
        
        self.config: Dict[str, Any] = {}
        self.security_config: Dict[str, Any] = {}
        self.commands: Dict[str, Any] = {}
        
        self._load_config()
    
    def _load_config(self):
        """Load all configuration files."""
        # Load main config
        config_file = self.config_dir / "config.yaml"
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
            # merge missing defaults (including new AI settings)
            self._merge_defaults(self.config, self._get_default_config())
            self._save_config()
        else:
            self.config = self._get_default_config()
            self._save_config()
        
        # Load security config
        security_file = self.config_dir / "security.yaml"
        if security_file.exists():
            with open(security_file, 'r', encoding='utf-8') as f:
                self.security_config = yaml.safe_load(f) or {}
        else:
            self.security_config = self._get_default_security_config()
            self._save_security_config()
        
        # Load commands
        commands_file = self.config_dir / "commandes.json"
        if commands_file.exists():
            with open(commands_file, 'r', encoding='utf-8') as f:
                self.commands = json.load(f)
        else:
            self.commands = {}
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'language': 'fr',
            'wake_word': 'hey assistant',
            'model_path': 'model/vosk-model-small-fr-0.22',
            'speech_recognition': {
                'sample_rate': 16000,
                'block_size': 8000,
                'energy_threshold': 300,
                'pause_threshold': 0.8
            },
            'text_to_speech': {
                'rate': 150,
                'volume': 0.9,
                'voice': None  # Use default voice
            },
            'security': {
                'require_confirmation': True,
                'command_timeout': 30,
                'enable_whitelist': True,
                'auto_execute_inferred_commands': True,
                'use_ai_fallback': False,
                'ai_model': 'google/flan-t5-small'
            },
            'plugins': {
                'enabled': ['system', 'web', 'time']
            },
            'ui': {
                'mode': 'cli',  # 'cli' or 'gui'
                'show_transcription': True,
                'color_output': True
            },
            'logging': {
                'level': 'INFO',
                'file': 'data/logs/assistant.log',
                'max_size_mb': 10,
                'backup_count': 5
            }
        }
    
    def _get_default_security_config(self) -> Dict[str, Any]:
        """Get default security configuration."""
        return {
            'critical_commands': [
                'éteins le pc',
                'redémarre le système',
                'supprime définitivement'
            ],
            'whitelist': [],  # Empty = all allowed
            'blacklist': [],
            'require_confirmation_for': [
                'poweroff',
                'reboot',
                'rm -rf',
                'shutdown'
            ],
            'max_command_length': 500,
            'allowed_command_prefixes': [
                'xdg-open',
                'xdotool',
                'gnome-',
                'date',
                'df',
                'free',
                'scrot'
            ]
        }
    
    def _save_config(self):
        """Save main configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        config_file = self.config_dir / "config.yaml"
        with open(config_file, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
    
    def _save_security_config(self):
        """Save security configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        security_file = self.config_dir / "security.yaml"
        with open(security_file, 'w', encoding='utf-8') as f:
            yaml.dump(self.security_config, f, default_flow_style=False, allow_unicode=True)
    
    def _merge_defaults(self, base: Dict[str, Any], defaults: Dict[str, Any]):
        """Recursively merge missing values from defaults into base."""
        for k, v in defaults.items():
            if k not in base:
                base[k] = v
            else:
                if isinstance(v, dict) and isinstance(base[k], dict):
                    self._merge_defaults(base[k], v)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'speech_recognition.sample_rate')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        Set a configuration value.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self._save_config()
    
    def is_command_critical(self, command: str) -> bool:
        """Check if a command is critical and requires confirmation."""
        critical_commands = self.security_config.get('critical_commands', [])
        return command.lower().strip() in [c.lower() for c in critical_commands]
    
    def is_command_allowed(self, command: str) -> bool:
        """Check if a command is allowed based on whitelist/blacklist."""
        # Check blacklist first
        blacklist = self.security_config.get('blacklist', [])
        if any(blocked in command.lower() for blocked in blacklist):
            return False
        
        # Check whitelist if enabled
        whitelist = self.security_config.get('whitelist', [])
        if whitelist:  # If whitelist is not empty, enforce it
            return any(allowed in command.lower() for allowed in whitelist)
        
        return True
    
    def reload_commands(self):
        """Reload commands from file."""
        commands_file = self.config_dir / "commandes.json"
        if commands_file.exists():
            with open(commands_file, 'r', encoding='utf-8') as f:
                self.commands = json.load(f)
