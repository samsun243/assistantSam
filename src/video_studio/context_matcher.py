import os
import random
from src.video_studio.config import VideoConfig
from src.utils.logger import Logger

class ContextMatcher:
    """
    Associe les images fournies par l'utilisateur aux moments clés (beats).
    Règle absolue : utiliser les propres images du créateur en boucle continue.
    """
    def __init__(self):
        self.images_dir = VideoConfig.IMAGES_DIR
        self.user_images = []
        self._load_user_assets()

    def _load_user_assets(self):
        try:
            files = os.listdir(self.images_dir)
            valid_exts = [".jpg", ".jpeg", ".png", ".webp"]
            
            self.user_images = [
                os.path.join(self.images_dir, f)
                for f in files if os.path.splitext(f)[1].lower() in valid_exts
            ]
            self.user_images.sort() # Ordre alphabétique pour le storytelling du client
            Logger.info(f"🖼️ Moteur de Sélectivité : {len(self.user_images)} pellicules détectées.")
        except FileNotFoundError:
            Logger.warning("⚠️ Dossier d'images non trouvé.")

    def map_images_to_beats(self, beats, total_duration):
        """
        Découpe la timeline de la vidéo selon les 'Basses/Drops' marqués par librosa,
        et attribue les images du dossier à ces segments temporels rythmiques.
        """
        if not self.user_images:
            Logger.warning("⚠️ Vous devez placer des images dans assets/images/.")
            return []
            
        mapping = []
        num_images = len(self.user_images)
        
        # Filtre intelligent pour ne pas épilepter l'écran (ex: max un cut toutes les X secondes)
        filtered_beats = []
        last_beat = 0
        for b in beats:
            # On ne change d'image que s'il s'est écoulé au moins 2 secondes depuis le dernier flash majeur
            if b - last_beat >= 2.0:
                filtered_beats.append(b)
                last_beat = b
                
        start_time = 0.0
        
        for k, end_time in enumerate(filtered_beats):
            # Assigner l'image utilisateur de façon tournante
            img_path = self.user_images[k % num_images]
            mapping.append({
                "image": img_path,
                "start": start_time,
                "end": end_time
            })
            start_time = end_time
            
        # Fin de la musique (Dernier clip vidéo)
        if start_time < total_duration:
            img_path = self.user_images[len(filtered_beats) % num_images]
            mapping.append({
                "image": img_path,
                "start": start_time,
                "end": total_duration
            })
            
        Logger.success(f"🎬 Séquenceur IA généré avec {len(mapping)} scènes parfaitement au beat !")
        return mapping
