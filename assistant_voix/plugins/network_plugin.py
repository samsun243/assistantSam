"""
Network Plugin.
Handles network management including WiFi, Bluetooth, VPN, and network info.
"""

import os
import subprocess
import re
from .base_plugin import BasePlugin


class NetworkPlugin(BasePlugin):
    """Plugin for network management."""
    
    def get_commands(self):
        """Get network commands."""
        return {
            "active le wifi": "WIFI_ON",
            "désactive le wifi": "WIFI_OFF",
            "active le bluetooth": "BLUETOOTH_ON",
            "désactive le bluetooth": "BLUETOOTH_OFF",
            "quelle est mon adresse ip": "SHOW_IP",
            "mon ip": "SHOW_IP",
            "connecte le vpn": "VPN_CONNECT",
            "déconnecte le vpn": "VPN_DISCONNECT",
            "active le mode avion": "AIRPLANE_ON",
            "désactive le mode avion": "AIRPLANE_OFF",
            "statut réseau": "NETWORK_STATUS",
        }
    
    def execute(self, phrase: str, action: str, arg: str = "") -> bool:
        """Execute network command."""
        try:
            if action == "WIFI_ON":
                return self._wifi_control(True)
            
            elif action == "WIFI_OFF":
                return self._wifi_control(False)
            
            elif action == "BLUETOOTH_ON":
                return self._bluetooth_control(True)
            
            elif action == "BLUETOOTH_OFF":
                return self._bluetooth_control(False)
            
            elif action == "SHOW_IP":
                return self._show_ip()
            
            elif action == "VPN_CONNECT":
                return self._vpn_control(True)
            
            elif action == "VPN_DISCONNECT":
                return self._vpn_control(False)
            
            elif action == "AIRPLANE_ON":
                return self._airplane_mode(True)
            
            elif action == "AIRPLANE_OFF":
                return self._airplane_mode(False)
            
            elif action == "NETWORK_STATUS":
                return self._network_status()
            
            return False
            
        except Exception as e:
            print(f"❌ Network plugin error: {e}")
            return False
    
    def _wifi_control(self, enable: bool) -> bool:
        """Enable or disable WiFi."""
        try:
            action = "on" if enable else "off"
            subprocess.run(
                ["nmcli", "radio", "wifi", action],
                check=True,
                timeout=3
            )
            status = "activé" if enable else "désactivé"
            print(f"📡 WiFi {status}")
            return True
        except FileNotFoundError:
            print("⚠️  nmcli non installé (NetworkManager)")
            return False
        except Exception as e:
            print(f"❌ Erreur WiFi: {e}")
            return False
    
    def _bluetooth_control(self, enable: bool) -> bool:
        """Enable or disable Bluetooth."""
        try:
            action = "on" if enable else "off"
            subprocess.run(
                ["rfkill", "unblock" if enable else "block", "bluetooth"],
                check=True,
                timeout=2
            )
            status = "activé" if enable else "désactivé"
            print(f"📶 Bluetooth {status}")
            return True
        except Exception as e:
            print(f"❌ Erreur Bluetooth: {e}")
            return False
    
    def _show_ip(self) -> bool:
        """Show IP address."""
        try:
            # Get local IP
            result = subprocess.run(
                ["ip", "route", "get", "1"],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                match = re.search(r'src\s+(\S+)', result.stdout)
                if match:
                    local_ip = match.group(1)
                    print(f"🌐 Adresse IP locale : {local_ip}")
            
            # Get public IP (optional)
            try:
                result = subprocess.run(
                    ["curl", "-s", "ifconfig.me"],
                    capture_output=True,
                    text=True,
                    timeout=3
                )
                if result.returncode == 0 and result.stdout:
                    print(f"🌍 Adresse IP publique : {result.stdout.strip()}")
            except:
                pass
            
            return True
        except Exception as e:
            print(f"❌ Erreur IP: {e}")
            return False
    
    def _vpn_control(self, connect: bool) -> bool:
        """Connect or disconnect VPN."""
        try:
            # List VPN connections
            result = subprocess.run(
                ["nmcli", "connection", "show"],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            # Find VPN connection (look for 'vpn' in name)
            vpn_connections = []
            for line in result.stdout.split('\n'):
                if 'vpn' in line.lower():
                    parts = line.split()
                    if parts:
                        vpn_connections.append(parts[0])
            
            if not vpn_connections:
                print("⚠️  Aucune connexion VPN configurée")
                return False
            
            # Use first VPN connection
            vpn_name = vpn_connections[0]
            action = "up" if connect else "down"
            
            subprocess.run(
                ["nmcli", "connection", action, vpn_name],
                check=True,
                timeout=5
            )
            
            status = "connecté" if connect else "déconnecté"
            print(f"🔒 VPN {status}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur VPN: {e}")
            return False
    
    def _airplane_mode(self, enable: bool) -> bool:
        """Enable or disable airplane mode."""
        try:
            action = "on" if enable else "off"
            # Disable all radios
            subprocess.run(
                ["nmcli", "radio", "all", action],
                check=True,
                timeout=2
            )
            status = "activé" if enable else "désactivé"
            print(f"✈️  Mode avion {status}")
            return True
        except Exception as e:
            print(f"❌ Erreur mode avion: {e}")
            return False
    
    def _network_status(self) -> bool:
        """Show network status."""
        try:
            result = subprocess.run(
                ["nmcli", "general", "status"],
                capture_output=True,
                text=True,
                timeout=2
            )
            print(f"\n📊 Statut réseau:\n{result.stdout}")
            return True
        except Exception as e:
            print(f"❌ Erreur statut: {e}")
            return False
    
    def get_help(self):
        """Get help for network plugin."""
        return """
Plugin Réseau - Commandes disponibles:
  • active/désactive le wifi - Contrôle WiFi
  • active/désactive le bluetooth - Contrôle Bluetooth
  • quelle est mon adresse ip - Affiche IP
  • connecte/déconnecte le vpn - Contrôle VPN
  • active/désactive le mode avion - Mode avion
  • statut réseau - Affiche statut
"""
