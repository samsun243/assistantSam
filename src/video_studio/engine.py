import os
import sys
import glob
from src.video_studio.config import VideoConfig
from src.video_studio.audio_analyzer import AudioAnalyzer
from src.video_studio.context_matcher import ContextMatcher
from src.video_studio.context_ai import ContextAI
from src.video_studio.video_renderer import VideoRenderer
from src.utils.logger import Logger

def get_audio_file():
    files = glob.glob(os.path.join(VideoConfig.AUDIO_DIR, "*.[mM][pP]3")) + \
            glob.glob(os.path.join(VideoConfig.AUDIO_DIR, "*.[wW][aA][vV]"))
    if files:
        return os.path.basename(files[0])
    return None

def run_studio(audio_file=None):
    Logger.info("🚀 Lancement du AI Video Studio AUTOMATIK (O.M.E.G.A Engine)...")
    
    if not audio_file:
        audio_file = get_audio_file()
        
    if not audio_file:
        Logger.error("❌ Aucune piste trouvée : Placez un fichier audio (.mp3/.wav) dans assets/audio/")
        return
        
    audio_path = os.path.join(VideoConfig.AUDIO_DIR, audio_file)
    Logger.info(f"🎵 Piste automatiquement sélectionnée : {audio_file}")
        
    # --- ETAPE 1 : PyTorch / Librosa Audio Analysis ---
    analyzer = AudioAnalyzer(audio_path)
    if not analyzer.load_audio():
        return
        
    beats = analyzer.extract_beats()
    energy = analyzer.extract_energy()
    duration = analyzer.y.shape[0] / analyzer.sr
    
    # --- ETAPE 2 : Intelligence Artificielle    # --- ANALYSE DE CONTEXTE GLOBAL (v2) ---
    brain = ContextAI()
    segments = brain.transcribe_audio(audio_path)
    themes = brain.analyze_global_context(segments)
    
    # On télécharge les illustrations pour les thèmes majeurs
    theme_images = []
    for theme in themes:
        img_path = brain.find_and_download_smart_image(theme)
        if img_path:
            theme_images.append(img_path)
            
    # On prépare la timeline visuelle
    mapping = []
    user_images = glob.glob(os.path.join(VideoConfig.IMAGES_DIR, "*.jpg"))
    user_images += glob.glob(os.path.join(VideoConfig.IMAGES_DIR, "*.png"))
    
    # Mélange pour la variété
    all_images = theme_images + user_images
    
    if not all_images:
        Logger.error("❌ Aucune image trouvée (ni utilisateur, ni IA).")
        return
        
    Logger.info(f"🖼️ Moteur de Distribution : {len(theme_images)} images IA et {len(user_images)} images perso.")
    
    import random
    for i, seg in enumerate(segments):
        # On choisit une image (on boucle ou random)
        img = all_images[i % len(all_images)]
        mapping.append({
            "start": seg["start"],
            "end": seg["end"],
            "image": img
        })
        
    # --- RENDU FINAL ---
    renderer = VideoRenderer(audio_path)
    renderer.generate_video(mapping, audio_energy=energy)

if __name__ == "__main__":
    target_audio = sys.argv[1] if len(sys.argv) > 1 else None
    run_studio(target_audio)
