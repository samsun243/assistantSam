# 🚀 Guide de Lancement : Argent IA O.M.E.G.A

Ce guide vous explique comment démarrer votre bot selon vos préférences de marché.

## 1. Préparation des identifiants

Avant de lancer, assurez-vous que votre fichier `.env` contient les bonnes clés pour le marché choisi :

- **Pour la Crypto** : `BINANCE_API_KEY` et `BINANCE_API_SECRET`
- **Pour Deriv (Indices Synthétiques)** : `DERIV_TOKEN`, `DERIV_APP_ID` et `DERIV_ACCOUNT_ID`.

## 2. Commandes de lancement

Ouvrez votre terminal et utilisez l'une des commandes suivantes :

### A. Uniquement les Indices Synthétiques (Deriv)

*C'est le mode le plus rapide et le plus stable actuellement.*

```bash
python3 main.py live --mode=deriv
```

### B. Uniquement les Cryptomonnaies (Binance)

```bash
python3 main.py live --mode=crypto
```

### C. Mode Complet (Simultané)

*Scanne les deux marchés en même temps.*

```bash

python3 main.py live --mode=all
```

## 3. Paramètres de Sécurité (Actuels)

- **Mise Crypto** : 0.001 BTC (~65 USD) ou équivalent.
- **Mise Deriv** : 2 USD (Mode prudent).
- **Take Profit Deriv** : 10% de profit automatique.
- **Stop Loss Deriv** : 50% de perte maximale par trade.

## 4. Surveillance

Le bot affiche des logs en temps réel.

- **RSI > 70** : Zone de sur-achat (Signal de vente potentiel).

- **RSI < 30** : Zone de sur-vente (Signal d'achat potentiel).
- **MACD Cross** : Confirmation de tendance.

---

> [!TIP]
> Si vous voulez arrêter le bot à tout moment, appuyez sur **CTRL+C** dans le terminal.
