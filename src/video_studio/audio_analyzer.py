import librosa
import numpy as np
from src.utils.logger import Logger

class AudioAnalyzer:
    """
    Extrait les données mathématiques et rythmiques de la piste audio
    pour générer le montage vidéo.
    """
    def __init__(self, audio_path):
        self.audio_path = audio_path
        self.y = None
        self.sr = None
        self.beats = []
        self.energy = []

    def load_audio(self):
        Logger.info(f"🎧 Chargement de la piste audio : {self.audio_path}")
        try:
            self.y, self.sr = librosa.load(self.audio_path, sr=None)
            Logger.success("✅ Piste audio chargée en mémoire Tensor.")
            return True
        except Exception as e:
            Logger.error(f"❌ Échec du chargement audio : {e}")
            return False

    def extract_beats(self):
        """Extrait les moments exacts (en secondes) d'impact musical (kicks/snares)."""
        if self.y is None:
            Logger.error("Veuillez charger l'audio en premier.")
            return []
            
        Logger.info("🥁 Analyse des beats en cours (Tempo/Kicks)...")
        # L'IA musicale trouve le BPM et les instants précis de frappes
        tempo, beat_frames = librosa.beat.beat_track(y=self.y, sr=self.sr)
        
        # Convertir les index de frames en timestamps décimaux (secondes)
        self.beats = librosa.frames_to_time(beat_frames, sr=self.sr)
        
        # tempo peut être un float array avec librosa récent
        bpm = tempo[0] if isinstance(tempo, (list, np.ndarray)) else tempo
        Logger.success(f"✅ {len(self.beats)} impacts majeurs détectés (BPM Machine : {bpm:.1f}).")
        return self.beats

    def extract_energy(self, frame_length=2048, hop_length=512):
        """
        Calcule l'intensité RMS du spectre global pour faire pulser les effets visuels.
        (Ex: Opacité d'impact, vitesse du Zoom 'Ken Burns').
        """
        if self.y is None:
            return []
            
        Logger.info("⚡ Génération de la courbe d'énergie du Mastér... ")
        rms = librosa.feature.rms(y=self.y, frame_length=frame_length, hop_length=hop_length)[0]
        
        # Normalisation ML (Minimum 0.0, Maximum 1.0)
        rms_normalized = rms / np.max(rms)
        self.energy = rms_normalized
        Logger.success("✅ Modèle d'Énergie Audio généré et normalisé.")
        return self.energy

    def get_time_array(self, hop_length=512):
        """Récupère l'axe des temps associé au Tensor d'énergie."""
        if self.y is None:
            return []
        return librosa.frames_to_time(np.arange(len(self.energy)), sr=self.sr, hop_length=hop_length)
