import pandas_ta as ta
import pandas as pd
import numpy as np

class StrategyEngine:
    def __init__(self):
        pass

    def apply_indicators(self, df):
        if df is None or df.empty:
            return None
        df = df.copy()
        
        # Tendance de fond (200) et court terme (20/50)
        df.ta.ema(length=20, append=True)
        df.ta.ema(length=50, append=True)
        df.ta.ema(length=200, append=True)
        
        # RSI pour le momentum
        df.ta.rsi(length=14, append=True)
        
        # MACD pour les croisements
        df.ta.macd(fast=12, slow=26, signal=9, append=True)
        
        # Bollinger Bands pour la volatilité et les bornes de prix
        df.ta.bbands(length=20, std=2, append=True)

        # ATR pour le Stop Loss dynamique et mesurer la volatilité réelle
        df.ta.atr(length=14, append=True)
        
        return df

    def generate_signal(self, df, sentiment_score=0):
        """
        Génère un signal basé sur une confluence multi-indicateurs (Niveau OMEGA).
        """
        if df is None or len(df) < 200: # On a besoin de 200 bars pour l'EMA 200
            return "HOLD", 0
        
        last = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 1. Extraction des valeurs sécurisée (pandas_ta peut changer les noms selon la version)
        close = last['close']
        rsi = last.get('RSI_14', 0)
        ema_200 = last.get('EMA_200', close)
        ema_50 = last.get('EMA_50', close)
        macd = last.get('MACD_12_26_9', 0)
        macd_signal = last.get('MACDs_12_26_9', 0)
        
        # Recherche dynamique des colonnes Bollinger (peuvent être BBL_20_2.0, BBL_20_2.0_2.0, etc.)
        bb_lower_cols = [c for c in df.columns if c.startswith('BBL_20')]
        bb_upper_cols = [c for c in df.columns if c.startswith('BBU_20')]
        
        bb_lower = last[bb_lower_cols[0]] if bb_lower_cols else close
        bb_upper = last[bb_upper_cols[0]] if bb_upper_cols else close
        
        atr = last.get('ATRr_14', last.get('ATR_14', 0))
        
        # 2. Détection des croisements MACD
        bullish_macd = macd > macd_signal and prev.get('MACD_12_26_9', 0) <= prev.get('MACDs_12_26_9', 0)
        bearish_macd = macd < macd_signal and prev.get('MACD_12_26_9', 0) >= prev.get('MACDs_12_26_9', 0)
        
        signal = "HOLD"
        
        # --- LOGIQUE D'ACHAT (CONFLUENCE) ---
        # Stratégie 1 (Tendance) : Au-dessus de l'EMA 200 + Croisement MACD haussier + Pas en sur-achat
        # Stratégie 2 (Rebond) : RSI extrême (< 30) au contact de la bande inférieure de Bollinger
        if close > ema_200 and bullish_macd and rsi < 70:
            signal = "BUY"
        elif rsi < 30 and close <= bb_lower * 1.005:
            signal = "BUY"
                    
        # --- LOGIQUE DE VENTE (CONFLUENCE) ---
        # Stratégie 1 (Tendance) : Sous l'EMA 200 + Croisement MACD baissier + Pas en sur-vente
        # Stratégie 2 (Rejet) : RSI extrême (> 70) au contact de la bande supérieure de Bollinger
        if close < ema_200 and bearish_macd and rsi > 30:
            signal = "SELL"
        elif rsi > 70 and close >= bb_upper * 0.995:
            signal = "SELL"

        # 3. Filtrage par sentiment (IA)
        if signal == "BUY" and sentiment_score < -0.2:
            signal = "HOLD"
        elif signal == "SELL" and sentiment_score > 0.2:
            signal = "HOLD"
            
        return signal, atr
