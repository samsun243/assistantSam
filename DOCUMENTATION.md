# 📚 Documentation Officielle : Argent IA O.M.E.G.A

Cette documentation centralise tout ce que vous devez savoir pour exploiter votre bot de trading haute fréquence (HFT).

---

## 🚀 1. Guide de Lancement (Commandes)

Le bot est modulaire. Vous pouvez choisir votre marché au démarrage :

| Commande | Marché Ciblé | Description |
| :--- | :--- | :--- |
| `python3 main.py live --mode=deriv` | **Deriv** | Uniquement les indices synthétiques (Forex/Synth). |
| `python3 main.py live --mode=crypto` | **Binance** | Uniquement le Bitcoin (BTC) et l'Ethereum (ETH). |
| `python3 main.py live --mode=all` | **Global** | Scan simultané des deux marchés. |

---

## 📊 2. Stratégie de Trading (Algorithme)

Le bot utilise une stratégie combinée **RSI + MACD** sur des bougies de **5 minutes**.

### 🟢 Signal d'ACHAT (BUY)
- **Condition 1** : Croisement haussier du MACD (la ligne bleue passe au-dessus de la ligne orange).
- **Condition 2** : RSI inférieur à **65** (on n'achète pas si le marché est déjà trop haut).

### 🔴 Signal de VENTE (SELL)
- **Condition 1** : Croisement baissier du MACD (la ligne bleue passe en-dessous de la ligne orange).
- **Condition 2** : RSI supérieur à **35** (on ne vend pas si le marché est déjà trop bas).

---

## 🛡️ 3. Gestion des Risques (Paramètres Actuels)

### Marché Deriv (Synthétiques)
- **Type d'ordre** : Rise / Fall (Haut / Bas).
- **Mise (Stake)** : **2.00 USD**.
- **Durée du contrat** : 5 minutes.
- **Sécurité** : Le bot attend la fin du contrat avant de reprendre une position.

### Marché Binance (Crypto)
- **Mise (Stake)** : **0.001 BTC** (environ 65 USD).
- **Mode** : Spot trading (Achat/Vente immédiate).

---

## 📡 4. Notifications Discord
- Le bot envoie une notification riche à chaque fois qu'un ordre est **exécuté**.
- Les messages incluent le Symbole, le Type d'ordre, le Prix et le Volume.
- Si le bot est en `HOLD`, il n'envoie rien (pas de spam).

---

## 🐢 5. Notes sur les Performances
- **Démarrage** : Le bot peut mettre **30 à 60 secondes** à s'initialiser à cause de la RAM limitée sur certains systèmes. C'est normal.
- **Safety Timeout** : Si Binance met trop de temps à répondre, le bot passe automatiquement à Deriv pour ne pas rater d'opportunité.

---

> [!TIP]
> Pour arrêter le bot en toute sécurité, utilisez **CTRL+C** dans votre terminal.
