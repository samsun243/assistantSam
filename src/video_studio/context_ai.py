import os
import whisper
import nltk
from duckduckgo_search import DDGS
import requests
import time
from src.utils.logger import Logger
from src.video_studio.config import VideoConfig

class ContextAI:
    """
    Le Cerveau d'Intelligence Artificielle du Studio Vidéo.
    1. Écoute l'audio et transcrit le contenu grâce à Whisper (Modèle PyTorch).
    2. Analyse sémantiquement les phrases (sans recourir à ChatGPT).
    3. Fouille le web publiquement pour trouver les images manquantes.
    """
    def __init__(self):
        Logger.info("🧠 Initialisation du Cerveau d'Analyse 100% Gratuit...")
        # On précharge la grammaire basique de NLTK
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)
            nltk.download('averaged_perceptron_tagger', quiet=True)
            nltk.download('punkt_tab', quiet=True)
            nltk.download('averaged_perceptron_tagger_eng', quiet=True)

        Logger.info("🎙️ Chargement du modèle PyTorch Whisper (Base - No Quotas) sur le SSD...")
        # 'base' est ultra rapide sur tout processeur, aucune clé d'API requise.
        self.whisper_model = whisper.load_model("base")
        self.ddgs = DDGS()
        self.history = set() # Cache pour les images déjà cherchées

    def transcribe_audio(self, audio_path):
        """Écoute la piste et retourne les mots chronométrés."""
        Logger.info(f"👂 Whisper écoute et transcrit l'audio ({audio_path})...")
        result = self.whisper_model.transcribe(audio_path)
        
        segments = []
        for seg in result["segments"]:
            segments.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"]
            })
            
        Logger.success(f"✅ {len(segments)} phrases transcrites avec précision sémantique !")
        return segments

    def analyze_global_context(self, segments):
        """Analyse tout le texte pour en extraire l'essence (Themes Majeurs)."""
        full_text = " ".join([seg['text'] for seg in segments])
        tokens = nltk.word_tokenize(full_text)
        tags = nltk.pos_tag(tokens)
        
        # On cherche les noms communs/propres de +7 lettres les plus fréquents
        banned = ['chaque', 'aujourd', 'comment', 'quand', 'quelque', 'pendant', 'vraiment', 'encore', 'instant']
        candidates = [
            word.lower() for word, pos in tags 
            if pos in ['NN', 'NNP'] 
            and len(word) >= 7 
            and word.lower() not in banned
        ]
        
        from collections import Counter
        most_common = Counter(candidates).most_common(5) # Top 5 thèmes
        themes = [word for word, count in most_common]
        
        Logger.info(f"🧬 Analyse sémantique terminée. Thèmes détectés : {', '.join(themes)}")
        return themes

    def find_and_download_smart_image(self, keyword):
        """Fouille Web HD avec protection anti-ban et fallback intelligent."""
        if not keyword: return None
        if keyword.lower() in self.history: return None
        self.history.add(keyword.lower())
        
        Logger.info(f"🕵️‍♂️ L'Agent tente d'illustrer : '{keyword}'")
        
        # On essaie DDGS avec un délai mais sans forcer si 403 persiste
        try:
            time.sleep(2.0)
            results = self.ddgs.images(f"{keyword} wallpaper 4k", max_results=1)
            
            if results:
                img_url = results[0]['image']
                safe_name = "".join(c if c.isalnum() else "_" for c in keyword)
                path = os.path.join(VideoConfig.IMAGES_DIR, f"ai_theme_{safe_name}.jpg")
                
                resp = requests.get(img_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                if resp.status_code == 200:
                    with open(path, 'wb') as f:
                        f.write(resp.content)
                    Logger.success(f"🌠 Thème illustré : {safe_name}.jpg")
                    return path
        except Exception as e:
            # Si 403 ou erreur, on ne bloque pas le studio
            pass
            
        return None
