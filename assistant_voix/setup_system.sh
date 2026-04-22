#!/bin/bash

# Script de configuration système pour Sam-Core
# Ce script installe ZRAM pour l'optimisation de la RAM et ydotool pour le contrôle du clavier.

echo "🚀 Configuration système pour Sam-Core..."

# 1. Mise à jour et installation des paquets
echo "📦 Installation de zram-tools et ydotool..."
sudo apt-get update
sudo apt-get install -y zram-tools ydotool

# 2. Activation de ZRAM (Optimisation 8Go RAM)
echo "⚡ Activation de ZRAM..."
sudo systemctl enable zram-tools
sudo systemctl start zram-tools
echo "✅ ZRAM activé. Votre RAM est maintenant compressée pour plus d'efficacité."

# 3. Configuration de ydotool (mains virtuelles sous Wayland)
echo "🔌 Configuration de ydotool..."
# Créer le daemon ydotool s'il n'existe pas
sudo systemctl enable ydotoold
sudo systemctl start ydotoold

# Ajouter l'utilisateur courant au groupe pour utiliser ydotool sans sudo
sudo usermod -aG input $USER

echo "🎉 Configuration terminée !"
echo "⚠️ IMPORTANT : Veuillez vous déconnecter et vous reconnecter à votre session Linux pour que les changements de groupe prennent effet."
echo "Vous pourrez ensuite lancer Sam avec 'python3 main.py'"
