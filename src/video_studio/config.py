import os

class VideoConfig:
    # Configurations vidéo par défaut
    FPS = 60
    RESOLUTION = (1920, 1080) # 16:9 (YouTube / Standard)
    
    # Chemins principaux du projet
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(os.path.dirname(BASE_DIR)) # Remonte à /argentIA
    ASSETS_DIR = os.path.join(PROJECT_ROOT, "video_studio", "assets")
    IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
    AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
    OUTPUT_DIR = os.path.join(PROJECT_ROOT, "video_studio", "renders")
    
    @classmethod
    def get_output_path(cls, filename="final_cut.mp4"):
        return os.path.join(cls.OUTPUT_DIR, filename)

    @classmethod
    def setup_directories(cls):
        """Vérifie et crée l'architecture si nécessaire."""
        for directory in [cls.IMAGES_DIR, cls.AUDIO_DIR, cls.OUTPUT_DIR]:
            os.makedirs(directory, exist_ok=True)
            
    @classmethod
    def set_portrait_mode(cls):
        """Bascule le rendu vidéo en format TikTok / YouTube Shorts (9:16)"""
        cls.RESOLUTION = (1080, 1920)

# On initialise automatiquement les dossiers virtuels si non-existants
VideoConfig.setup_directories()
