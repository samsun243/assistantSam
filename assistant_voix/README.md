# 🎤 Assistant Vocal Linux - Version 2.0

Un assistant vocal intelligent pour Linux avec reconnaissance vocale en français, système de plugins extensible et interface graphique.

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Fonctionnalités

### 🎯 Fonctionnalités Principales

- **Reconnaissance vocale** en français avec Vosk
- **Mot de réveil** personnalisable ("Hey Assistant")
- **Confirmation vocale** pour les commandes critiques
- **Système de plugins** extensible
- **Interface CLI** colorée et **interface GUI** Tkinter
- **Historique des commandes** avec horodatage
- **Sécurité renforcée** avec liste blanche/noire
- **Configuration YAML** flexible

### 🔌 Plugins Intégrés

- **Système** : Gestion des applications, fenêtres, raccourcis clavier
- **Web** : Recherches Google/DuckDuckGo, ouverture de sites, YouTube
- **Temps** : Affichage de l'heure et de la date en français
- **Média** : Contrôle lecture, volume, navigation pistes
- **Énergie** : Luminosité, verrouillage, mise en veille
- **Réseau** : WiFi, Bluetooth, VPN, informations IP
- **Processus** : Gestion processus, utilisation CPU/RAM
- **Fenêtres** : Navigation fenêtres, bureaux virtuels, disposition
- **Presse-papiers** : Lecture, copie, historique
- **Automatisation** : Contrôle souris, scroll, macros personnalisées
- **Éditeur de Texte** : Dictée, formatage, ponctuation, correction

## 📋 Prérequis

- **OS** : Linux (Debian/Ubuntu recommandé)
- **Python** : 3.8 ou supérieur
- **Microphone** : Configuré et fonctionnel
- **Espace disque** : ~100 MB pour le modèle Vosk

## 🚀 Installation

### Installation Automatique (Recommandée)

```bash
cd assistant_voix
chmod +x INSTALL.sh
./INSTALL.sh
```

Le script d'installation va :

1. Installer les dépendances système (portaudio, xdotool, etc.)
2. Créer un environnement virtuel Python
3. Installer les dépendances Python
4. Télécharger le modèle Vosk français
5. Configurer l'application

### Installation Manuelle

```bash
# 1. Installer les dépendances système
sudo apt update
sudo apt install python3-pip portaudio19-dev python3-tk xdotool python3-venv \
    playerctl brightnessctl wmctrl xclip curl

# 2. Créer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# 3. Installer les dépendances Python
pip install -r requirements.txt

# 4. Télécharger le modèle Vosk
wget https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip
unzip vosk-model-small-fr-0.22.zip
mkdir -p model
mv vosk-model-small-fr-0.22 model/
rm vosk-model-small-fr-0.22.zip

# 5. Créer les répertoires nécessaires
mkdir -p data/logs config

### Tunnel distant (accès mobile)

Le script `tunnel.sh` permet d'exposer l'interface web via un tunnel HTTPS (localhost.run).
Pour une connexion plus robuste installez `autossh` :

```bash
sudo apt install autossh
```

Si `autossh` est présent, `tunnel.sh` l'utilisera automatiquement pour maintenir la connexion.
Sinon, le script relancera `ssh` en boucle lorsqu'il détecte une déconnexion.
```

## 🎮 Utilisation

### 🛠️ Personnalisation des commandes
Le fichier `config/commandes.json` contient les associations phrase→commande exécutée par
`core/command_executor`. Vous pouvez y ajouter vos propres entrées
(frases en français, chemins absolus, requêtes web, etc.). Quelques exemples
sont déjà fournis ; n'hésitez pas à compléter :

```json
{
  "ouvre spotify": "xdg-open https://open.spotify.com",
  "affiche l'ip": "hostname -I",
  "recherche google *": "xdg-open \"https://www.google.com/search?q={0}\" &"
}
```

### 🧠 Commandes non reconnues
Si la phrase prononcée ne correspond à aucune commande définie, le système
essaie d'inférer une intention (ouvrir un programme, effectuer une recherche…)
via une heuristique simple. Si cette heuristique échoue et que l'option
`security.use_ai_fallback` est activée, une petite IA locale ou en ligne est
appelée pour proposer une traduction phrase→commande. Cela permet d'utiliser
des modèles open‑source (GPT4All, Llama 2, Flan‑T5, …) ou l'API HuggingFace sans
clé payante. Le modèle par défaut est `google/flan-t5-small`, mais vous pouvez
le modifier dans les paramètres (`security.ai_model`).

Par défaut (conf `security.auto_execute_inferred_commands`),
la commande suggérée (heuristique ou IA) est exécutée automatiquement ; vous
pouvez désactiver ce comportement dans l'onglet **Paramètres** de l'interface
web et consulter l'historique des commandes inférées.

Le journal des inférences est également accessible via l'API :
`GET /api/history/inferred` (utile pour audit ou pour collecte de statistiques).

### 🔐 Sécurité
Le fichier `config/security.yaml` permet de protéger les commandes dangereuses
(commande « critiques » nécessitant confirmation, listes blanches/noires, etc.).
Le paramètre `security.auto_execute_inferred_commands` se trouve dans le
`config/config.yaml` général (il est automatiquement ajouté lors du
premier démarrage si absent).


### Démarrage Rapide

```bash
# Mode CLI (interface en ligne de commande)
./run.sh

# Mode GUI (interface graphique)
./run.sh --mode gui

# Sans mot de réveil (écoute continue)
./run.sh --no-wake-word

# Mode debug
./run.sh --debug
```

### Commandes Vocales

#### Commandes Système

- "**ouvre [application]**" - Ouvre une application
- "**ferme la fenêtre**" - Ferme la fenêtre active
- "**minimise la fenêtre**" - Minimise la fenêtre active
- "**copie / colle / coupe**" - Raccourcis clavier
- "**sélectionne tout**" - Sélectionne tout le texte
- "**ouvre le terminal**" - Ouvre un terminal
- "**capture écran**" - Prend une capture d'écran
- "**affiche l'espace disque**" - Affiche l'utilisation du disque
- "**affiche l'utilisation de la mémoire**" - Affiche l'utilisation RAM

#### Commandes Web

- "**recherche [terme]**" - Recherche sur Google
- "**recherche duckduckgo [terme]**" - Recherche sur DuckDuckGo
- "**va sur [site]**" - Ouvre un site web
- "**youtube [terme]**" - Recherche sur YouTube
- "**ouvre le navigateur**" - Ouvre le navigateur web

#### Commandes Temps

- "**quelle heure est-il**" - Affiche l'heure actuelle
- "**quelle est la date**" - Affiche la date complète
- "**quel jour sommes-nous**" - Affiche le jour de la semaine

#### Commandes de Contrôle

- "**aide**" - Affiche l'aide
- "**arrête / stop / quitte**" - Arrête l'assistant
- "**liste les plugins**" - Liste les plugins chargés

#### Contrôle Média 🎵

- "**pause / reprends**" - Contrôle lecture
- "**piste suivante / précédente**" - Navigation pistes
- "**monte / baisse le volume**" - Ajustement volume
- "**volume à [X]%**" - Volume spécifique (ex: "volume à 50%")
- "**mute / démute**" - Couper/activer le son

> **Astuce Spotify** : si vous souhaitez piloter Spotify directement, installez la dépendance Python `spotipy` dans l'environnement virtuel (`pip install spotipy`),
> créez une application dans le [tableau de bord développeur Spotify](https://developer.spotify.com/dashboard/applications),
> puis exportez les variables d'environnement suivantes avant de lancer l'assistant :
>
> ```bash
> export SPOTIPY_CLIENT_ID="<votre_client_id>"
> export SPOTIPY_CLIENT_SECRET="<votre_client_secret>"
> export SPOTIPY_REDIRECT_URI="http://localhost:5000/api/spotify/callback"
> ```
>
> Dans l'interface web (http://localhost:5000), utilisez le bouton **CONNEXION** du widget Spotify pour ouvrir la page d'autorisation.
> Après avoir accepté, le token sera sauvegardé dans `config/spotify_token.json` et le lecteur apparaîtra dans le tableau de bord.
> Tant que l'authentification n'est pas complétée, la console affiche : `Spotify: Not authorized (waiting for login)`.

#### Gestion Énergie 🔋

- "**augmente / baisse la luminosité**" - Ajustement luminosité
- "**luminosité à [X]%**" - Luminosité spécifique
- "**verrouille l'écran**" - Verrouillage
- "**mets en veille**" - Suspension
- "**éteins / allume l'écran**" - Contrôle écran

#### Réseau 🌐

- "**active / désactive le wifi**" - Contrôle WiFi
- "**active / désactive le bluetooth**" - Contrôle Bluetooth
- "**quelle est mon adresse ip**" - Affiche IP locale et publique
- "**connecte / déconnecte le vpn**" - Contrôle VPN
- "**statut réseau**" - Affiche statut réseau complet

#### Processus 💻

- "**liste les processus**" - Top 10 processus par CPU
- "**quelles applications sont ouvertes**" - Liste apps GUI
- "**ferme [application]**" - Ferme une application (ex: "ferme firefox")
- "**utilisation cpu / ram**" - Affiche usage ressources
- "**nettoie la mémoire**" - Libère mémoire cache

#### Fenêtres 🪟

- "**fenêtre suivante / précédente**" - Navigation fenêtres
- "**bureau suivant / précédent**" - Navigation bureaux virtuels
- "**va au bureau [N]**" - Bureau spécifique (ex: "va au bureau 2")
- "**fenêtre à gauche / droite / haut / bas**" - Position fenêtre
- "**plein écran**" - Toggle plein écran
- "**maximise / restaure**" - Maximiser/restaurer fenêtre
- "**va sur [app]**" - Activer application (ex: "va sur firefox")

#### Presse-papiers 📋

- "**lis le presse-papiers**" - Affiche contenu
- "**copie [texte]**" - Copie texte dans presse-papiers
- "**efface le presse-papiers**" - Vide le presse-papiers

#### Automatisation 🤖

- "**clique / double clique / clique droit**" - Contrôle souris
- "**scroll vers le haut / bas**" - Défilement
- "**déplace la souris**" - Centrer souris
- "**exécute [macro]**" - Exécute macro personnalisée

#### Édition de Texte ✍️

**Dictée :**

- "**écris [texte]**" - Tape du texte (ex: "écris bonjour")
- "**nouvelle ligne**" - Retour à la ligne
- "**nouveau paragraphe**" - Double retour à la ligne
- "**espace**" / "**tabulation**" - Caractères spéciaux

**Suppression :**

- "**efface**" / "**supprime**" - Supprime caractère précédent
- "**efface le mot**" - Supprime mot précédent
- "**efface la ligne**" - Supprime ligne entière
- "**efface tout**" - Supprime tout le texte

**Sélection :**

- "**sélectionne le mot**" - Sélectionne mot actuel
- "**sélectionne la ligne**" - Sélectionne ligne actuelle
- "**sélectionne tout**" - Sélectionne tout (Ctrl+A)
- "**sélectionne [N] mots**" - Sélectionne N mots (ex: "sélectionne 3 mots")

**Navigation :**

- "**début de ligne**" / "**fin de ligne**" - Déplace curseur
- "**mot suivant**" / "**mot précédent**" - Navigation par mot
- "**ligne suivante**" / "**ligne précédente**" - Navigation par ligne
- "**début du document**" / "**fin du document**" - Début/fin

**Formatage :**

- "**majuscule**" - Convertit sélection en MAJUSCULES
- "**minuscule**" - Convertit sélection en minuscules
- "**capitalise**" - Première lettre en majuscule
- "**gras**" / "**italique**" / "**souligne**" - Formatage texte (Ctrl+B/I/U)

**Ponctuation :**

- "**point**" (.), "**virgule**" (,), "**point virgule**" (;)
- "**point d'interrogation**" (?), "**point d'exclamation**" (!)
- "**deux points**" (:), "**guillemets**" (")
- "**parenthèse ouvrante/fermante**" ( )
- "**tiret**" (-), "**underscore**" (_)
- "**arobase**" (@), "**dièse**" (#), "**dollar**" ($)

**Correction :**

- "**annule**" - Annuler dernière action (Ctrl+Z)
- "**refais**" - Refaire action (Ctrl+Y)
- "**remplace [X] par [Y]**" - Recherche et remplace (ex: "remplace bonjour par salut")

**Commandes Spéciales :**

- "**sauvegarde**" - Sauvegarder fichier (Ctrl+S)
- "**cherche [texte]**" - Ouvre recherche avec texte (Ctrl+F)

## ⚙️ Configuration

### Fichier Principal : `config/config.yaml`

```yaml
# Langue et mot de réveil
language: fr
wake_word: assistant

# Chemin du modèle Vosk
model_path: model/vosk-model-small-fr-0.22

# Paramètres de reconnaissance vocale
speech_recognition:
  sample_rate: 16000
  block_size: 8000

# Paramètres de synthèse vocale
text_to_speech:
  rate: 150        # Vitesse de parole
  volume: 0.9      # Volume (0.0 à 1.0)

# Plugins activés
plugins:
  enabled:
    - system
    - web
    - time
    - media
    - power
    - network
    - process
    - window
    - clipboard
    - automation
    - text_editor

# Interface utilisateur
ui:
  mode: cli        # 'cli' ou 'gui'
  color_output: true
```

### Sécurité : `config/security.yaml`

```yaml
# Commandes critiques nécessitant confirmation
critical_commands:
  - éteins le pc
  - redémarre le système

# Commandes interdites
blacklist:
  - rm -rf /
  - mkfs
```

### Commandes Personnalisées : `config/commandes.json`

Ajoutez vos propres commandes :

```json
{
  "ouvre firefox": "firefox &",
  "lance spotify": "spotify &",
  "éteins l'écran": "xset dpms force off"
}
```

## 🔌 Créer un Plugin

Créez un fichier `plugins/mon_plugin.py` :

```python
from plugins.base_plugin import BasePlugin

class MonPlugin(BasePlugin):
    def get_commands(self):
        return {
            "ma commande": "MON_ACTION"
        }
    
    def execute(self, phrase, action, arg=""):
        if action == "MON_ACTION":
            # Votre code ici
            print("Action exécutée !")
            return True
        return False
    
    def get_help(self):
        return "Mon plugin - Commandes disponibles: ..."
```

Activez-le dans `config/config.yaml` :

```yaml
plugins:
  enabled:
    - system
    - web
    - time
    - mon  # Nom du fichier sans '_plugin.py'
```

## 📁 Structure du Projet

```
assistant_voix/
├── main.py                      # Point d'entrée principal
├── requirements.txt             # Dépendances Python

## 🔗 Intégrations et Sécurité (Guide rapide)

- API Token : vous pouvez protéger l'API web avec un token. Placez le token dans `config/api_token.txt` ou exportez `ASSISTANT_API_TOKEN` en variable d'environnement. L'interface web permet d'envoyer le token dans l'en-tête `X-API-Token` (stocké localement dans le navigateur pour les requêtes).

- Spotify : un plugin prototype `plugins/spotify_plugin.py` utilise `spotipy`. Pour l'activer, installez les dépendances et configurez :

  1. Exportez `SPOTIPY_CLIENT_ID`, `SPOTIPY_CLIENT_SECRET` et `SPOTIPY_REDIRECT_URI`.
  2. Lancez l'auth flow pour obtenir un token (voir documentation Spotipy).
  3. Le plugin est un squelette — il nécessite que vous complétiez l'authentification initiale.

- Google Calendar : un plugin squelette `plugins/calendar_plugin.py` est fourni. Pour l'utiliser, créez `config/credentials.json` et obtenez `token.json` via OAuth2 (Google Calendar API). Le plugin nécessite configuration manuelle.

- Windows volume : support `pycaw` ajouté pour un contrôle précis du volume sur Windows. Installez `pycaw` et `comtypes` si vous utilisez Windows.

Pour des instructions complètes d'intégration (OAuth flows), demande-moi et j'ajouterai une page pas à pas ainsi que des endpoints d'auth automatisés.
├── INSTALL.sh                   # Script d'installation
├── README.md                    # Documentation
├── run.sh                       # Script de lancement
│
├── core/                        # Modules principaux
│   ├── config_manager.py        # Gestion configuration
│   ├── speech_recognition.py   # Reconnaissance vocale
│   ├── text_to_speech.py       # Synthèse vocale
│   └── command_executor.py     # Exécution commandes
│
├── plugins/                     # Système de plugins
│   ├── plugin_manager.py       # Gestionnaire plugins
│   ├── base_plugin.py          # Classe de base
│   ├── system_plugin.py        # Commandes système
│   ├── web_plugin.py           # Recherches web
│   └── time_plugin.py          # Date/heure
│
├── ui/                          # Interfaces utilisateur
│   ├── gui.py                  # Interface graphique
│   └── cli.py                  # Interface CLI
│
├── utils/                       # Utilitaires
│   ├── logger.py               # Système de logging
│   ├── security.py             # Sécurité
│   └── helpers.py              # Fonctions utilitaires
│
├── config/                      # Configuration
│   ├── config.yaml             # Config principale
│   ├── security.yaml           # Config sécurité
│   └── commandes.json          # Commandes
│
├── data/                        # Données
│   └── logs/                   # Fichiers de log
│
└── model/                       # Modèle Vosk
    └── vosk-model-small-fr-0.22/
```

## 🐛 Dépannage

### Le microphone ne fonctionne pas

```bash
# Tester le microphone
arecord -d 5 test.wav
aplay test.wav

# Lister les périphériques audio
arecord -l
```

### Erreur "Model not found"

```bash
# Vérifier que le modèle est présent
ls -la model/vosk-model-small-fr-0.22/

# Re-télécharger si nécessaire
./INSTALL.sh
```

### Problèmes de permissions

```bash
# Donner les permissions d'exécution
chmod +x main.py run.sh INSTALL.sh
```

### Erreur d'import de modules

```bash
# Réactiver l'environnement virtuel
source .venv/bin/activate

# Réinstaller les dépendances
pip install -r requirements.txt
```

## 🔧 Options Avancées

### Changer la voix

```python
# Lister les voix disponibles
python3 -c "from core.text_to_speech import TextToSpeech; tts = TextToSpeech(); tts.list_voices()"

# Modifier dans config.yaml
text_to_speech:
  voice: "voice_id_here"
```

### Ajuster la sensibilité du microphone

```yaml
speech_recognition:
  energy_threshold: 300  # Augmenter si trop sensible
  pause_threshold: 0.8   # Temps de pause avant fin de phrase
```

## 📝 Logs

Les logs sont stockés dans `data/logs/assistant.log` avec rotation automatique.

```bash
# Voir les logs en temps réel
tail -f data/logs/assistant.log

# Voir les dernières erreurs
grep ERROR data/logs/assistant.log
```

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :

- Créer des plugins
- Améliorer la documentation
- Signaler des bugs
- Proposer de nouvelles fonctionnalités

## 📄 Licence

MIT License - Libre d'utilisation et de modification

## 🙏 Remerciements

- **Vosk** pour la reconnaissance vocale offline
- **pyttsx3** pour la synthèse vocale
- **xdotool** pour l'automatisation système

## 📞 Support

Pour toute question ou problème :

- Consultez la section Dépannage
- Vérifiez les logs dans `data/logs/`
- Activez le mode debug : `./run.sh --debug`

---

**Fait avec ❤️ pour la communauté Linux**
