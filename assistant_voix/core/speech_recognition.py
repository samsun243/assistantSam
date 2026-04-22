"""
Speech Recognition Module using Vosk.
Handles wake word detection and continuous speech recognition.
"""

import queue
import json
import sys
import sounddevice as sd
import vosk
import math
import numpy as np
try:
    import webrtcvad
    VAD_AVAILABLE = True
except Exception:
    VAD_AVAILABLE = False
from typing import Optional, Callable
from pathlib import Path
from utils.logger import get_logger


logger = get_logger()
# Lazy import for socketio to avoid circular dependency or head-less issues
socketio = None


class SpeechRecognizer:
    """Handles speech recognition with wake word detection."""
    
    def __init__(self, model_path: str, sample_rate: int = 16000, 
                 wake_word: Optional[str] = None, callback: Optional[Callable] = None):
        """
        Initialize the speech recognizer.
        
        Args:
            model_path: Path to Vosk model directory
            sample_rate: Audio sample rate in Hz
            wake_word: Wake word to activate listening (None = always active)
            callback: Function to call when speech is recognized
        """
        self.model_path = Path(model_path)
        self.sample_rate = sample_rate
        self.wake_word = wake_word.lower() if wake_word else None
        self.callback = callback
        
        # State
        self.is_listening = False
        self.is_active = wake_word is None  # Active if no wake word
        self.audio_queue = queue.Queue()
        
        # Initialize Vosk model
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {self.model_path}")
        
        self.model = vosk.Model(str(self.model_path))
        self.recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
        
        # For wake word detection, use a separate recognizer
        if self.wake_word:
            self.wake_recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)

        # Voice Activity Detection (optional)
        self.use_vad = VAD_AVAILABLE
        self.vad = None
        if self.use_vad:
            try:
                # webrtcvad supports 8000, 16000, 32000, 48000
                if self.sample_rate in (8000, 16000, 32000, 48000):
                    self.vad = webrtcvad.Vad(2)
                else:
                    self.use_vad = False
            except Exception:
                self.use_vad = False
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback for audio input stream."""
        if status:
            logger.warning(f"Audio status: {status}")
        self.audio_queue.put(bytes(indata))
    
    def start(self):
        """Start the speech recognition."""
        self.is_listening = True
        
        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=4000, # Reduced from 8000 for more frequent updates (sensitivity)
            dtype='int16',
            channels=1,
            callback=self._audio_callback
        ):
            print(f"🎤 Reconnaissance vocale démarrée (taux : {self.sample_rate} Hz)")
            print(f"ℹ️  Périphérique audio par défaut : {sd.query_devices(kind='input')['name']}")
            
            if self.wake_word:
                print(f"💤 En attente du mot de réveil : '{self.wake_word}'")
            else:
                print("👂 Écoute des commandes...")
            
            buffer = b''
            in_speech = False
            silence_frames = 0
            required_silence = 10

            while self.is_listening:
                try:
                    data = self.audio_queue.get()
                    
                    # Calculate mic level (Signal energy/RMS) for visual feedback
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    rms = np.sqrt(np.mean(audio_data.astype(np.float32)**2))
                    # Normalize RMS to 0-100 scale (approximate)
                    level = min(100, int(rms / 300 * 100))
                    
                    # Emit to Web UI
                    global socketio
                    if socketio is None:
                        try:
                            from web.app import socketio as sio
                            socketio = sio
                        except:
                            socketio = False # Failed once, don't try again immediately or handle specially

                    if socketio:
                        try:
                            socketio.emit('mic_level', {'level': level})
                        except:
                            pass

                    buffer += data

                    if self.use_vad and self.vad:
                        # Process in 30ms frames
                        frame_ms = 30
                        frame_bytes = int(self.sample_rate * 2 * (frame_ms / 1000.0))
                        while len(buffer) >= frame_bytes:
                            frame = buffer[:frame_bytes]
                            buffer = buffer[frame_bytes:]
                            is_speech = False
                            try:
                                is_speech = self.vad.is_speech(frame, self.sample_rate)
                            except Exception:
                                is_speech = False

                            if self.wake_word and not self.is_active:
                                # Feed wake recognizer as well
                                try:
                                    if self.wake_recognizer.AcceptWaveform(frame):
                                        result = json.loads(self.wake_recognizer.Result())
                                        text = result.get("text", "").lower()
                                        if self.wake_word in text:
                                            self.is_active = True
                                            in_speech = True
                                            silence_frames = 0
                                            if self.callback:
                                                self.callback("__WAKE_WORD_DETECTED__", is_wake_word=True)
                                except Exception:
                                    pass
                                continue

                            if is_speech:
                                in_speech = True
                                silence_frames = 0
                                try:
                                    if self.recognizer.AcceptWaveform(frame):
                                        result = json.loads(self.recognizer.Result())
                                        text = result.get("text", "").strip()
                                        if text:
                                            if self.callback:
                                                self.callback(text, is_wake_word=False)
                                            if self.wake_word:
                                                self.is_active = False
                                    else:
                                        partial = json.loads(self.recognizer.PartialResult())
                                        partial_text = partial.get("partial", "")
                                        if partial_text and self.callback:
                                            self.callback(partial_text, is_wake_word=False, is_partial=True)
                                except Exception as e:
                                    logger.error(f"Recognizer error: {e}")
                            else:
                                if in_speech:
                                    silence_frames += 1
                                    if silence_frames > required_silence:
                                        # Force final result
                                        try:
                                            result = json.loads(self.recognizer.FinalResult())
                                            text = result.get("text", "").strip()
                                            if text and self.callback:
                                                self.callback(text, is_wake_word=False)
                                        except Exception:
                                            pass
                                        in_speech = False
                                        silence_frames = 0
                                        if self.wake_word:
                                            self.is_active = False
                        # end while frame processing
                    else:
                        # Fallback to original behaviour when VAD not available
                        if self.wake_word and not self.is_active:
                            # Listen for wake word
                            if self.wake_recognizer.AcceptWaveform(data):
                                result = json.loads(self.wake_recognizer.Result())
                                text = result.get("text", "").lower()
                                if self.wake_word in text:
                                    self.is_active = True
                                    print(f"✅ Mot de réveil détecté ! J'écoute les commandes...")
                                    if self.callback:
                                        self.callback("__WAKE_WORD_DETECTED__", is_wake_word=True)
                        else:
                            # Listen for commands
                            if self.recognizer.AcceptWaveform(data):
                                result = json.loads(self.recognizer.Result())
                                text = result.get("text", "").strip()
                                if text:
                                    print(f"🎧 Reconnu : {text}")
                                    if self.callback:
                                        self.callback(text, is_wake_word=False)
                                    if self.wake_word:
                                        self.is_active = False
                                        print(f"💤 En attente du mot de réveil : '{self.wake_word}'")
                            else:
                                # Handle partial results for real-time feedback
                                partial = json.loads(self.recognizer.PartialResult())
                                partial_text = partial.get("partial", "")
                                if partial_text and self.callback:
                                    self.callback(partial_text, is_wake_word=False, is_partial=True)
                
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    logger.error(f"Erreur reconnaissance vocale : {e}")
    
    def stop(self):
        """Stop the speech recognition."""
        self.is_listening = False
        print("🛑 Reconnaissance vocale arrêtée")
    
    def get_partial_result(self) -> str:
        """Get partial recognition result (for real-time feedback)."""
        result = json.loads(self.recognizer.PartialResult())
        return result.get("partial", "")
    
    def reset(self):
        """Reset the recognizer state."""
        self.recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
        if self.wake_word:
            self.wake_recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
        self.is_active = self.wake_word is None
