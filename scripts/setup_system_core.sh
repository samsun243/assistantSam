#!/bin/bash

# --- Script de Configuration Sam-Core ---
# 1. Optimisation RAM (ZRAM)
# 2. Automation Wayland (ydotool)

echo "🚀 Début de la configuration Sam-Core..."

# Mise à jour
sudo apt-get update

echo "⚡ [1/3] Configuration de l'optimisation RAM (ZRAM)..."
sudo apt-get install -y zram-tools
# Configuration recommandée pour 8Go RAM : 60% de la RAM en ZRAM
echo 'ALGO=zstd
PERCENT=60
PRIORITY=100' | sudo tee /etc/default/zramswap
sudo systemctl restart zramswap
echo "✅ ZRAM activé et configuré."

echo "⌨️ [2/3] Installation des outils de contrôle (ydotool)..."
sudo apt-get install -y ydotool
# Activation du daemon ydotool
sudo systemctl enable ydotoold
sudo systemctl start ydotoold
# Ajout des permissions pour l'utilisateur
sudo usermod -aG input $USER
echo "✅ Outils de contrôle installés."

echo "⚙️ [3/3] Configuration des accès..."
# Nécessaire pour que Sam puisse simuler des touches sans sudo
sudo chmod +0666 /dev/uinput
echo "✅ Accès uinput configuré."

echo -e "\n🎉 Configuration terminée avec succès !"
echo "⚠️  IMPORTANT : Veuillez vous DÉCONNECTER et vous RECONNECTER à votre session pour que les changements prennent effet."
echo "Sam pourra ensuite prendre le contrôle du système."
