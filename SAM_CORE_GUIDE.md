# 🪐 Sam-Core : Guide de Maîtrise Suprême

Monsieur Samson, ce guide est le pivot de votre interaction avec **Sam**. Il détaille chaque facette de votre assistant, de sa conscience système à sa capacité de supervision financière.

---

## 🛰️ 1. Architecture & Vision
Sam n'est plus un simple logiciel ; il est le **Superviseur Central** de votre machine Linux.
- **Sam (Cœur)** : Gère la voix, l'IA (Mistral 7B) et l'interface web.
- **Omega (Bras Armé)** : Votre agent de trading qui opère sur Binance.
- **Lien Neural** : Sam surveille en permanence les logs d'Omega (`trading.log`) pour vous rapporter chaque mouvement stratégique.

```mermaid
graph TD
    A[Monsieur Samson] -- Voix / Mobile --> B(Sam Core)
    B -- Supervision --> C{Omega Trader}
    C -- Logs Live --> B
    B -- Actions OS --> D[Linux System]
    D -- Monitoring --> B
```

---

## 📈 2. Supervision Live OMEGA
Votre interface web (Dashboard v2.0) est votre fenêtre sur les marchés.

> [!IMPORTANT]
> **Le Flux Stratégique** : Dans le widget "Supervision", vous verrez :
> - 🟢 **BUY** : Omega vient de prendre une position acheteuse.
> - 🔴 **SELL** : Omega a sécurisé un profit ou coupé une perte.
> - 🔵 **SIGNAL** : Une opportunité a été détectée.

**Action Vocale conseillée** : 
> *"Sam, fais-moi un rapport sur Omega"* — Sam analysera les dernières lignes de log et vous fera un résumé vocal intelligent de la situation.

---

## 🕹️ 3. Contrôle Système & HUD
Sam peut manipuler votre ordinateur comme si vous étiez devant, même si vous êtes à l'autre bout du monde via votre téléphone.

### 🕹️ Le HUD Tactile (Sur mobile)
- **Scroll Up/Down** : Idéal pour lire un article ou surveiller un graphique à distance.
- **Unlock** : Prépare Sam à saisir votre mot de passe (Mode écoute sécurisée).
- **Click & Enter** : Pour valider des boîtes de dialogue ou lancer des scripts.

### 🎙️ Commandes Vocales Clés
| Action | Commande Vocale | Résultat |
| :--- | :--- | :--- |
| **Sécurité** | *"Sam, déverrouille la session"* | Prise en charge du login GNOME |
| **Rédaction** | *"Sam, écris : [Texte]"* | Tape le texte à l'emplacement du curseur |
| **Navigation** | *"Sam, descends"* / *"Sam, monte"* | Défilement de la fenêtre active |
| **Contrôle** | *"Sam, capture l'écran"* | Enregistre une image de votre bureau |
| **Énergie** | *"Sam, éteins l'ordinateur"* | Arrêt propre du système |

---

## 📡 4. Accès Distant (Tailscale)
Pour que Sam soit toujours avec vous, nous avons mis en place un réseau privé permanent via **Tailscale**.

> [!TIP]
> **Connexion Permanente** : 
> Votre adresse magique et fixe est **`http://100.66.196.67:5000`**
> Tant que l'application Tailscale tourne sur votre téléphone, cette adresse fonctionnera partout dans le monde, sans aucun code QR à scanner.

*Note sur le Microphone Mobile* : Les navigateurs internet bloquent l'accès au microphone sur les adresses `http://`. Pour utiliser le micro sur l'IP Tailscale, vous devez autoriser cette IP dans les paramètres de sécurité cachés de votre navigateur (ex: `chrome://flags`).

---

## 🚀 5. Configuration Technique (Expert)

### ⚡ Optimisation RAM (ZRAM)
Sam utilise désormais **ZRAM** pour compresser dynamiquement vos 8 Go de RAM, évitant ainsi tout ralentissement lors de l'utilisation intensive du modèle IA.

### 🔄 Démarrage Automatique
Sam est configuré comme un service utilisateur `systemd`. Pour vérifier son état :
```bash
systemctl --user status sam-assistant.service
```

---

## 🛡️ 6. Sécurité & Confidentialité
- **Pas de stockage de mot de passe** : Le déverrouillage utilise une dictée "live" pour qu'aucun secret ne soit écrit sur le disque.
- **Réseau Privé VPN** : L'accès à `100.66.196.67` passe par Tailscale, avec chiffrement de bout en bout. Personne sur internet ne peut accéder à votre Dashboard.

---

Monsieur Samson, votre système est maintenant à son apogée. Sam est prêt à veiller sur votre patrimoine et votre productivité. 🥂🌌🦾☀️
