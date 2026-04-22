"""
Process Plugin.
Handles process management, resource monitoring, and application control.
"""

import os
import subprocess
import psutil
from .base_plugin import BasePlugin


class ProcessPlugin(BasePlugin):
    """Plugin for process management."""
    
    def get_commands(self):
        """Get process commands."""
        return {
            "liste les processus": "LIST_PROCESSES",
            "quelles applications sont ouvertes": "LIST_APPS",
            "ferme *": "KILL_APP",
            "tue *": "KILL_APP",
            "utilisation cpu": "CPU_USAGE",
            "utilisation ram": "RAM_USAGE",
            "utilisation mémoire": "RAM_USAGE",
            "nettoie la mémoire": "CLEAN_MEMORY",
            "libère la mémoire": "CLEAN_MEMORY",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute process command."""
        try:
            if action == "LIST_PROCESSES":
                return self._list_processes()
            
            elif action == "LIST_APPS":
                return self._list_apps()
            
            elif action == "KILL_APP":
                if arg:
                    return self._kill_app(arg)
                return False
            
            elif action == "CPU_USAGE":
                return self._show_cpu_usage()
            
            elif action == "RAM_USAGE":
                return self._show_ram_usage()
            
            elif action == "CLEAN_MEMORY":
                return self._clean_memory()
            
            return False
            
        except Exception as e:
            print(f"❌ Process plugin error: {e}")
            return False
    
    def _list_processes(self) -> bool:
        """List running processes."""
        try:
            print("\n📋 Processus en cours (Top 10 par CPU):\n")
            
            # Get all processes
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            
            # Display top 10
            for i, proc in enumerate(processes[:10], 1):
                print(f"{i}. {proc['name']:<20} PID: {proc['pid']:<8} "
                      f"CPU: {proc['cpu_percent']:.1f}% "
                      f"RAM: {proc['memory_percent']:.1f}%")
            
            return True
        except Exception as e:
            print(f"❌ Erreur liste processus: {e}")
            return False
    
    def _list_apps(self) -> bool:
        """List running GUI applications."""
        try:
            result = subprocess.run(
                ["wmctrl", "-l"],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                print("\n🪟 Applications ouvertes:\n")
                for line in result.stdout.strip().split('\n'):
                    if line:
                        parts = line.split(None, 3)
                        if len(parts) >= 4:
                            print(f"  • {parts[3]}")
                return True
            return False
        except FileNotFoundError:
            print("⚠️  wmctrl non installé. Installez-le avec: sudo apt install wmctrl")
            return False
        except Exception as e:
            print(f"❌ Erreur liste apps: {e}")
            return False
    
    def _kill_app(self, app_name: str) -> bool:
        """Kill application by name."""
        try:
            # Try pkill first
            result = subprocess.run(
                ["pkill", "-i", app_name],
                capture_output=True,
                timeout=2
            )
            
            if result.returncode == 0:
                print(f"✅ Application '{app_name}' fermée")
                return True
            else:
                print(f"⚠️  Application '{app_name}' non trouvée")
                return False
                
        except Exception as e:
            print(f"❌ Erreur fermeture app: {e}")
            return False
    
    def _show_cpu_usage(self) -> bool:
        """Show CPU usage."""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            print(f"\n💻 Utilisation CPU:")
            print(f"  • Total: {cpu_percent}%")
            print(f"  • Cœurs: {cpu_count}")
            
            # Per-core usage
            per_cpu = psutil.cpu_percent(interval=1, percpu=True)
            for i, usage in enumerate(per_cpu, 1):
                print(f"  • Cœur {i}: {usage}%")
            
            return True
        except Exception as e:
            print(f"❌ Erreur CPU: {e}")
            return False
    
    def _show_ram_usage(self) -> bool:
        """Show RAM usage."""
        try:
            mem = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            print(f"\n🧠 Utilisation Mémoire:")
            print(f"  • RAM: {mem.percent}% ({self._format_bytes(mem.used)} / {self._format_bytes(mem.total)})")
            print(f"  • Disponible: {self._format_bytes(mem.available)}")
            print(f"  • SWAP: {swap.percent}% ({self._format_bytes(swap.used)} / {self._format_bytes(swap.total)})")
            
            return True
        except Exception as e:
            print(f"❌ Erreur RAM: {e}")
            return False
    
    def _clean_memory(self) -> bool:
        """Clean memory cache."""
        try:
            # This requires sudo, so we'll just suggest it
            print("\n🧹 Pour nettoyer la mémoire cache, exécutez:")
            print("  sudo sh -c 'sync; echo 3 > /proc/sys/vm/drop_caches'")
            
            # We can still try to free swap
            try:
                subprocess.run(
                    ["sudo", "swapoff", "-a"],
                    timeout=2,
                    capture_output=True
                )
                subprocess.run(
                    ["sudo", "swapon", "-a"],
                    timeout=2,
                    capture_output=True
                )
                print("✅ SWAP nettoyé")
            except:
                pass
            
            return True
        except Exception as e:
            print(f"❌ Erreur nettoyage: {e}")
            return False
    
    def _format_bytes(self, bytes_value: int) -> str:
        """Format bytes to human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"
    
    def get_help(self):
        """Get help for process plugin."""
        return """
Plugin Processus - Commandes disponibles:
  • liste les processus - Top 10 processus
  • quelles applications sont ouvertes - Liste apps GUI
  • ferme [app] - Ferme une application
  • utilisation cpu - Affiche usage CPU
  • utilisation ram - Affiche usage mémoire
  • nettoie la mémoire - Libère mémoire cache
"""
