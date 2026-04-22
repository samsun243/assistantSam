import sys
import time
import os
import asyncio
import argparse

# Correctif critique pour le chargement d'OpenBLAS sur certains environnements Linux
os.environ["OPENBLAS_CORETYPE"] = "x86_64"

async def run_live_mode(mode_choice):
    """Mode Bot Autonome modulaire (Crypto / Deriv / All)."""
    from src.utils.logger import Logger
    from src.strategies.strategy import StrategyEngine
    from src.utils.discord_notifier import DiscordNotifier
    
    from src.execution.risk_manager import RiskManager
    
    Logger.info(f"🚀 Démarrage de l'agent O.M.E.G.A (Mode: {mode_choice})...")
    
    # 1. Initialisation des composants selon le choix
    binance_data, binance_executor = None, None
    deriv_data, deriv_executor = None, None
    sentiment_ai = None
    
    strategy = StrategyEngine()
    notifier = DiscordNotifier()
    risk_manager = RiskManager(risk_per_trade=0.01, max_sl_percent=0.03) # Risk 1%, Max SL 3%

    if mode_choice in ["crypto", "all"]:
        try:
            from src.data.binance_data_manager import BinanceDataManager
            from src.execution.binance_executor import BinanceExecutor
            Logger.info("⏳ Initialisation module Crypto...")
            binance_data = BinanceDataManager()
            binance_executor = BinanceExecutor()
            Logger.info("✅ Module Crypto (Binance) initialisé.")
        except Exception as e:
            Logger.error(f"⚠️ Échec initialisation Crypto (Binance ignoré) : {e}")

    if mode_choice in ["deriv", "all"]:
        from src.data.deriv_data_manager import DerivDataManager
        from src.execution.deriv_executor import DerivExecutor
        deriv_data = DerivDataManager()
        deriv_executor = DerivExecutor()
        Logger.info("✅ Module Deriv (Synthétiques) initialisé.")

    # Optionnel: IA de sentiment (peut être activée via un flag futur ou config)
    sentiment_active = False # Désactivé par défaut pour la rapidité
    if sentiment_active:
        from src.strategies.llm_sentiment import LocalSentimentAnalyzer
        sentiment_ai = LocalSentimentAnalyzer()

    crypto_symbols = ["BTC/USDT", "ETH/USDT"] 
    deriv_symbols = ["1HZ100V", "R_75"] 

    while True:
        try:
            # Vérification globale du risque
            if not risk_manager.check_trading_allowed():
                await asyncio.sleep(300) # Pause de 5 minutes si limite atteinte
                continue

            # --- SCAN CRYPTO ---
            if binance_data:
                for symbol in crypto_symbols:
                    df = binance_data.get_historical_data(symbol, "5m", 250)
                    if df is not None and len(df) >= 200:
                        df = strategy.apply_indicators(df)
                        score = sentiment_ai.get_market_sentiment() if sentiment_ai else 0.0
                        signal, atr = strategy.generate_signal(df, score)
                        
                        last = df.iloc[-1]
                        close = last['close']
                        Logger.info(f"Analyse {symbol} | RSI: {last['RSI_14']:.2f} | Signal: {signal}")
                        
                        if signal != "HOLD":
                            sl, tp = risk_manager.get_exit_levels(signal, close, atr)
                            Logger.success(f"🔥 Signal {signal} détecté sur {symbol}! (SL: {sl}, TP: {tp})")
                            res = binance_executor.execute_order(symbol, signal.lower(), 0.001, sl=sl, tp=tp)
                            if res and res.success: 
                                notifier.notify_trade(symbol, signal, 0.001, res.price, status=f"SL: {sl}")
                                # Ici on pourrait enregistrer le trade pour le RiskManager

            # --- SCAN DERIV ---
            if deriv_data:
                for symbol in deriv_symbols:
                    df = await deriv_data.get_historical_data(symbol, "5m", 250)
                    if df is not None and len(df) >= 200:
                        df = strategy.apply_indicators(df)
                        signal, atr = strategy.generate_signal(df, 0.0)
                        
                        last = df.iloc[-1]
                        Logger.info(f"Analyse {symbol} | RSI: {last['RSI_14']:.2f} | Signal: {signal}")
                        
                        if signal != "HOLD":
                            Logger.success(f"🔥 Signal {signal} détecté sur {symbol}!")
                            success = await deriv_executor.execute_multiplier_order(symbol, signal.lower(), 2)
                            if success: notifier.notify_trade(symbol, signal, 2, 0)

            await asyncio.sleep(60)
            
        except Exception as e:
            Logger.error(f"Erreur dans la boucle: {e}")
            await asyncio.sleep(10)

def main():
    parser = argparse.ArgumentParser(description="Bot Argent IA - Mode Live")
    parser.add_argument("command", choices=["live", "test"], help="Commande à exécuter")
    parser.add_argument("--mode", choices=["crypto", "deriv", "all"], default="all", help="Marché à cibler")
    
    args = parser.parse_args()

    if args.command == "live":
        asyncio.run(run_live_mode(args.mode))
    else:
        print("Mode test en cours de développement.")

if __name__ == "__main__":
    main()
