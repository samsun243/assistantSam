#!/bin/bash
# Script pour lancer MetaTrader 5 et le serveur de pont Python simultanément

echo "--------------------------------------------------"
echo "🌟 LANCEMENT DU STUDIO TRADING FOREX (MT5)"
echo "--------------------------------------------------"

# 1. Lancement de MetaTrader 5 en arrière-plan
echo "[1/2] Démarrage de MetaTrader 5 (Wine)..."
wine "/home/samson/.wine/drive_c/Program Files/MetaTrader 5/terminal64.exe" &
sleep 5

# 2. Lancement du serveur RPYC Python Windows
echo "[2/2] Démarrage du serveur de pont (RPYC)..."
wine pywine/python.exe src/mt5_bridge_server.py
