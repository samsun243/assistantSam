#!/bin/bash
# Installation script for Voice Assistant Linux

set -e  # Exit on error

echo "╔═══════════════════════════════════════════════════════╗"
echo "║                                                       ║"
echo "║     🎤  INSTALLATION ASSISTANT VOCAL LINUX  🎤        ║"
echo "║                                                       ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${RED}❌ Ne pas exécuter ce script en tant que root${NC}"
    exit 1
fi

echo -e "${BLUE}📦 Étape 1/5 : Installation des dépendances système${NC}"
echo "Mise à jour des paquets..."
sudo apt update

echo "Installation des paquets requis..."
sudo apt install -y python3-pip portaudio19-dev python3-tk xdotool python3-venv \
    playerctl brightnessctl wmctrl xclip curl

echo -e "\n${BLUE}🐍 Étape 2/5 : Création de l'environnement virtuel Python${NC}"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo -e "${GREEN}✅ Environnement virtuel créé${NC}"
else
    echo -e "${YELLOW}⚠️  Environnement virtuel existant détecté${NC}"
fi

echo -e "\n${BLUE}📚 Étape 3/5 : Installation des dépendances Python${NC}"
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "\n${BLUE}🗣️  Étape 4/5 : Téléchargement du modèle Vosk (français)${NC}"
if [ ! -d "model/vosk-model-small-fr-0.22" ]; then
    echo "Téléchargement du modèle (environ 40 MB)..."
    wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip
    
    echo "Extraction du modèle..."
    unzip -q vosk-model-small-fr-0.22.zip
    
    # Move to model directory
    mkdir -p model
    mv vosk-model-small-fr-0.22 model/
    
    # Cleanup
    rm vosk-model-small-fr-0.22.zip
    
    echo -e "${GREEN}✅ Modèle Vosk téléchargé et installé${NC}"
else
    echo -e "${YELLOW}⚠️  Modèle Vosk déjà présent${NC}"
fi

echo -e "\n${BLUE}⚙️  Étape 5/5 : Configuration finale${NC}"

# Create necessary directories
mkdir -p data/logs
mkdir -p config

# Create launcher script
cat > run.sh << 'EOF'
#!/bin/bash
# Launcher script for Voice Assistant

cd "$(dirname "$0")"
source .venv/bin/activate
python3 main.py "$@"
EOF

chmod +x run.sh
chmod +x main.py

echo -e "${GREEN}✅ Script de lancement créé (run.sh)${NC}"

echo ""
echo "╔═══════════════════════════════════════════════════════╗"
echo "║                                                       ║"
echo "║          ✅  INSTALLATION TERMINÉE !  ✅              ║"
echo "║                                                       ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}Pour démarrer l'assistant :${NC}"
echo -e "  ${BLUE}./run.sh${NC}                    # Mode CLI"
echo -e "  ${BLUE}./run.sh --mode gui${NC}         # Mode GUI"
echo ""
echo -e "${GREEN}Pour plus d'options :${NC}"
echo -e "  ${BLUE}./run.sh --help${NC}"
echo ""
echo -e "${YELLOW}Note :${NC} Assurez-vous que votre microphone est configuré correctement."
echo ""
