"""
Helper utilities for the voice assistant.
"""

import re
import unicodedata
from difflib import SequenceMatcher


def normalize_text(text: str) -> str:
    """
    Normalize text for better matching.
    
    Args:
        text: Text to normalize
        
    Returns:
        Normalized text
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove accents
    text = ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score (0.0 to 1.0)
    """
    # Normalize both texts
    text1 = normalize_text(text1)
    text2 = normalize_text(text2)
    
    # Calculate similarity
    return SequenceMatcher(None, text1, text2).ratio()


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 1:
        return f"{int(seconds * 1000)}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"


def extract_number(text: str) -> int:
    """
    Extract first number from text.
    
    Args:
        text: Text containing number
        
    Returns:
        Extracted number or 0 if not found
    """
    match = re.search(r'\d+', text)
    if match:
        return int(match.group())
    return 0


def contains_any(text: str, keywords: list) -> bool:
    """
    Check if text contains any of the keywords.
    
    Args:
        text: Text to check
        keywords: List of keywords
        
    Returns:
        True if any keyword is found
    """
    text_lower = text.lower()
    return any(keyword.lower() in text_lower for keyword in keywords)
