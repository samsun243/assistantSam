from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import requests
from src.utils.logger import Logger

class LocalSentimentAnalyzer:
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()
        # API publique et gratuite pour récupérer les news cryptos
        self.news_url = "https://min-api.cryptocompare.com/data/v2/news/?lang=EN"
        Logger.info("🧠 Initialisation de l'IA de Sentiment Locale (VADER - 100% Gratuit)")

    def fetch_latest_crypto_news(self, limit=5):
        """Récupère les dernières news crypto gratuites"""
        try:
            response = requests.get(self.news_url, timeout=5)
            data = response.json()
            if data.get('Data'):
                return [item['title'] + ". " + item['body'] for item in data['Data'][:limit]]
            return []
        except Exception as e:
            Logger.error(f"Erreur de récupération des news pour l'IA: {e}")
            return []

    def get_market_sentiment(self):
        """Calcule un score de sentiment macro-économique avec l'IA locale."""
        news_texts = self.fetch_latest_crypto_news(limit=5)
        if not news_texts:
            return 0.0
            
        total_score = 0
        for text in news_texts:
            # compound: score global entre -1 (très négatif) et 1 (très positif)
            score = self.analyzer.polarity_scores(text)['compound']
            total_score += score
            
        avg_score = total_score / len(news_texts)
        Logger.info(f"🌍 Impact Macro/News évalué à {avg_score:.2f} (sur {len(news_texts)} articles récents).")
        return avg_score
