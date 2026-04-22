#!/bin/bash
# Script de lancement de l'assistant vocal

# Vérifier si l'environnement virtuel existe
if [ ! -d ".venv" ]; then
    echo "⚠️  Environnement virtuel non trouvé. Veuillez exécuter ./INSTALL.sh d'abord."
    exit 1
fi

# Activer l'environnement virtuel
source .venv/bin/activate

# Lancer l'application avec les arguments passés au script
python3 main.py "$@"
