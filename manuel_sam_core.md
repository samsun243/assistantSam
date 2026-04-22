# 🛠️ Manuel de Contrôle Système - Sam

Monsieur Samson, voici les commandes vocales que vous pouvez désormais utiliser avec Sam :

### 🔓 Session & Sécurité
- **"Sam, déverrouille"** ou **"Sam, débloque"**
  - *Action* : Sam réveillera l'écran, vous demandera votre mot de passe à voix haute, et le tapera en direct.
  - *Note* : Le mot de passe n'est pas enregistré par sécurité.

### ✍️ Saisie & Rédaction
- **"Sam, écris [votre texte]"** ou **"Sam, tape [votre texte]"**
  - *Action* : Sam saisit le texte là où se trouve votre curseur.
  - *Exemple* : "Sam, écris : Acheter du Bitcoin maintenant".

### 🖱️ Navigation & Gestes
- **"Sam, descends"** / **"Sam, monte"**
  - *Action* : Fait défiler la page active vers le haut ou le bas.
- **"Sam, clique"**
  - *Action* : Effectue un clic gauche à la position actuelle de la souris.
- **"Sam, entre"**
  - *Action* : Appuie sur la touche Entrée.

### 📁 Fenêtres & Dossiers
- **"Sam, ouvre le terminal"**
- **"Sam, ouvre le gestionnaire de fichiers"** (Ouvre votre dossier personnel)
- **"Sam, ouvre [Nom de l'app]"** (ex: "Sam, ouvre chrome")
- **"Sam, ferme la fenêtre"**
- **"Sam, capture écran"**

---

### 🚀 Activation Finale (Commandes à copier dans votre terminal)

Si vous avez déjà redémarré votre session, voici les dernières commandes pour activer Sam au démarrage :

```bash
mkdir -p ~/.config/systemd/user/
cp ~/argentIA/scripts/sam-assistant.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable sam-assistant.service
systemctl --user start sam-assistant.service
```
