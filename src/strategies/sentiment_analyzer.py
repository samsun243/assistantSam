from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from src.utils.logger import Logger

class SentimentAnalyzer:
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()

    def analyze_text(self, text):
        """Calcule le score de sentiment pour un texte donné."""
        if not text:
            return 0
        
        scores = self.analyzer.polarity_scores(text)
        # compound score entre -1 (très négatif) et 1 (très positif)
        return scores['compound']

    def is_bullish(self, texts, threshold=0.1):
        """Vérifie si le sentiment global est haussier."""
        if not texts:
            return True # Par défaut Neutre si pas de data
        
        avg_sentiment = sum(self.analyze_text(t) for t in texts) / len(texts)
        Logger.info(f"Sentiment Moyen: {avg_sentiment:.2f}")
        return avg_sentiment >= threshold

    def is_bearish(self, texts, threshold=-0.1):
        """Vérifie si le sentiment global est baissier."""
        if not texts:
            return True
            
        avg_sentiment = sum(self.analyze_text(t) for t in texts) / len(texts)
        return avg_sentiment <= threshold

    def filter_signal(self, technial_signal, news_texts):
        """Filtre un signal technique en utilisant le sentiment."""
        if technial_signal == "BUY":
            if self.is_bullish(news_texts):
                return "BUY"
            else:
                Logger.warning("Signal BUY bloqué par un sentiment négatif/neutre")
                return "HOLD"
        
        elif technial_signal == "SELL":
            if self.is_bearish(news_texts):
                return "SELL"
            else:
                Logger.warning("Signal SELL bloqué par un sentiment positif/neutre")
                return "HOLD"
                
        return technial_signal
