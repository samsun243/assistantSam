import os
try:
    from moviepy import ImageClip, concatenate_videoclips, AudioFileClip
except ImportError:
    from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip

from src.video_studio.config import VideoConfig
from src.utils.logger import Logger

class VideoRenderer:
    """
    Assemble les clips visuels sur la timeline temporelle dictée par l'IA musicale,
    et exporte la vidéo finale en haute définition.
    """
    def __init__(self, audio_path):
        self.audio_path = audio_path
        self.audio_clip = None
        self.fps = VideoConfig.FPS
        self.resolution = VideoConfig.RESOLUTION

    def load_audio(self):
        try:
            self.audio_clip = AudioFileClip(self.audio_path)
            Logger.info(f"🔊 Audio master chargé pour le compositing ({self.audio_clip.duration:.2f}s)")
            return True
        except Exception as e:
            Logger.error(f"❌ Erreur liée à MoviePy Audio: {e}")
            return False

    def zoom_in_effect(self, clip, zoom_ratio=0.04):
        """Effet Ken Burns : Zoom progressif fluide sur l'image."""
        def effect(get_frame, t):
            # Calcul du facteur de zoom temporel
            zoom = 1 + (zoom_ratio * t)
            return ImageClip(get_frame(t)).resized(zoom).get_frame(t)
            
        # Sur MoviePy v2, on utilise vfx.zoom ou une transformation
        # Pour rester compatible et puissant, on simule le zoom matriciel
        return clip.transform(effect)

    def generate_video(self, mapping, audio_energy=None):
        if not self.audio_clip:
            self.load_audio()
            
        Logger.info("🎥 Initialisation du moteur de rendu virtuel avec Effets...")
        clips = []
        
        for i, scene in enumerate(mapping):
            img_path = scene['image']
            start_t = scene['start']
            end_t = scene['end']
            duration = end_t - start_t
            
            try:
                # Création du clip de base
                clip = ImageClip(img_path)
                
                # Rezising intelligent pour remplir toute la résolution
                w, h = clip.size
                target_w, target_h = self.resolution
                ratio = max(target_w/w, target_h/h)
                
                if hasattr(clip, 'resized'):
                    clip = clip.resized(ratio)
                else:
                    clip = clip.resize(ratio)
                
                # Application de la durée
                if hasattr(clip, 'with_duration'):
                    clip = clip.with_duration(duration)
                else:
                    clip = clip.set_duration(duration)

                # --- AJOUT DES EFFETS ---
                # 1. Animation Ken Burns (Zoom progressif)
                clip = self.zoom_in_effect(clip, zoom_ratio=0.1)

                # 2. Transition en douceur (Opacity fade)
                try:
                    if hasattr(clip, 'with_fadein'):
                        clip = clip.with_fadein(0.4)
                    elif hasattr(clip, 'fadein'):
                        clip = clip.fadein(0.4)
                except:
                    pass

                clips.append(clip)
                
            except Exception as e:
                Logger.warning(f"⚠️ Impossible de traiter la pellicule {img_path}: {e}")
                
        if not clips:
            Logger.error("❌ Échec de la génération de la timeline. Aucun clip valide.")
            return False
            
        Logger.info(f"🎞️ Compositing de {len(clips)} clips avec animations Ken Burns...")
        final_video = concatenate_videoclips(clips, method="compose")
        
        if hasattr(final_video, 'with_audio'):
            final_video = final_video.with_audio(self.audio_clip)
        else:
            final_video = final_video.set_audio(self.audio_clip)
            
        output_file = VideoConfig.get_output_path("omega_final_render.mp4")
        Logger.info(f"⏳ Rendu Final en cours... Destination -> {output_file}")
        
        final_video.write_videofile(
            output_file, 
            fps=self.fps, 
            codec="libx264", 
            audio_codec="aac",
            preset="medium",
            threads=4,
            logger=None
        )
        
        Logger.success(f"🏆 MONTAGE PROFESSIONNEL TERMINÉ ! : {output_file}")
        return output_file
