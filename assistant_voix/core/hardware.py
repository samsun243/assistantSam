import os
import platform
import psutil
from typing import Dict, Any

class HardwareDetector:
    """Détecte les capacités du système pour optimiser l'IA."""
    
    @staticmethod
    def get_system_info() -> Dict[str, Any]:
        """Récupère les informations de base du système."""
        try:
            memory_gb = psutil.virtual_memory().total / (1024**3)
        except Exception:
            memory_gb = 8  # Fallback
        
        return {
            "platform": platform.system(),
            "arch": platform.machine(),
            "cpu_count": os.cpu_count() or 4,
            "memory_gb": memory_gb,
            "python_version": platform.python_version()
        }
    
    @staticmethod
    def get_performance_tier() -> str:
        """Détermine le niveau de performance basé sur le matériel."""
        info = HardwareDetector.get_system_info()
        memory_gb = info["memory_gb"]
        cpu_count = info["cpu_count"]
        
        if memory_gb >= 16 and cpu_count >= 8:
            return "high"
        elif memory_gb >= 8 and cpu_count >= 4:
            return "medium"
        else:
            return "low"

    @staticmethod
    def get_recommended_settings() -> Dict[str, Any]:
        """Recommande les réglages optimaux pour Mistral."""
        tier = HardwareDetector.get_performance_tier()
        info = HardwareDetector.get_system_info()
        
        if tier == "high":
            return {
                "threads": info["cpu_count"],
                "n_ctx": 8192,
                "batch_size": 512
            }
        elif tier == "medium":
            return {
                "threads": max(4, info["cpu_count"] - 2),
                "n_ctx": 4096,
                "batch_size": 256
            }
        else:
            return {
                "threads": max(2, info["cpu_count"]),
                "n_ctx": 2048,
                "batch_size": 128
            }

if __name__ == "__main__":
    print("--- Diagnostic Matériel Sam ---")
    info = HardwareDetector.get_system_info()
    tier = HardwareDetector.get_performance_tier()
    rec = HardwareDetector.get_recommended_settings()
    
    print(f"Système : {info['platform']} ({info['arch']})")
    print(f"RAM     : {info['memory_gb']:.1f} GB")
    print(f"CPU     : {info['cpu_count']} cœurs")
    print(f"Tier    : {tier.upper()}")
    print(f"Réglages recommandés : {rec}")
