"""
Security utilities for command validation.
"""

import re
from typing import List


class SecurityValidator:
    """Validates commands for security."""
    
    def __init__(self, config):
        """
        Initialize security validator.
        
        Args:
            config: Configuration manager instance
        """
        self.config = config
    
    def is_safe_command(self, command: str) -> bool:
        """
        Check if a command is safe to execute.
        
        Args:
            command: Command string to validate
            
        Returns:
            True if command is safe
        """
        # Check length
        max_length = self.config.security_config.get('max_command_length', 500)
        if len(command) > max_length:
            return False
        
        # Check for dangerous patterns
        dangerous_patterns = [
            r'rm\s+-rf\s+/',  # Recursive delete from root
            r':\(\)\{\s*:\|:&\s*\};:',  # Fork bomb
            r'mkfs\.',  # Format filesystem
            r'dd\s+if=.*of=/dev/',  # Disk overwrite
            r'>\s*/dev/sd',  # Write to disk device
            r'wget.*\|\s*sh',  # Download and execute
            r'curl.*\|\s*sh',  # Download and execute
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                return False
        
        # Check blacklist
        blacklist = self.config.security_config.get('blacklist', [])
        for blocked in blacklist:
            if blocked.lower() in command.lower():
                return False
        
        return True
    
    def sanitize_argument(self, arg: str) -> str:
        """
        Sanitize user input argument.
        
        Args:
            arg: Argument to sanitize
            
        Returns:
            Sanitized argument
        """
        # Remove potentially dangerous characters
        # Keep alphanumeric, spaces, and common safe characters
        sanitized = re.sub(r'[;&|`$(){}[\]<>]', '', arg)
        return sanitized.strip()
    
    def requires_confirmation(self, command: str) -> bool:
        """
        Check if command requires user confirmation.
        
        Args:
            command: Command to check
            
        Returns:
            True if confirmation is required
        """
        confirmation_list = self.config.security_config.get('require_confirmation_for', [])
        
        for pattern in confirmation_list:
            if pattern.lower() in command.lower():
                return True
        
        return False
