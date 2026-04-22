"""
Text-to-Speech Module using pyttsx3.
Handles voice synthesis with queue management.
"""

import pyttsx3
import threading
import queue
from typing import Optional


class TextToSpeech:
    """Handles text-to-speech synthesis."""
    
    def __init__(self, rate: int = 150, volume: float = 0.9, 
                 voice: Optional[str] = None, language: str = 'fr', silent_mode: bool = False):
        """
        Initialize the text-to-speech engine.
        
        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
            voice: Voice ID to use (None = default)
            language: Language code to auto-select voice if voice is None
            silent_mode: If True, only print text without speaking
        """
        self.rate = rate
        self.volume = volume
        self.voice = voice
        self.language = language
        self.silent_mode = silent_mode
        
        # Initialize engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        
        # Set voice if specified, otherwise auto-select based on language
        if voice:
            self.engine.setProperty('voice', voice)
        elif language:
            self._autoselect_voice(language)
        
        # Speech queue for async speaking
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        self.should_stop = False
        
        # Start speech thread
        self.speech_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.speech_thread.start()

    def _autoselect_voice(self, language: str):
        """Auto-select a voice based on language code."""
        try:
            voices = self.engine.getProperty('voices')
            selected_voice = None
            
            # Try to find a voice that matches the language
            # Priority: Exact ID match for common espeak voices
            priority_ids = {
                'fr': ['roa/fr', 'french', 'mb-fr1'],
                'en': ['gmw/en', 'english', 'mb-en1']
            }
            
            if language in priority_ids:
                for priority_id in priority_ids[language]:
                    for v in voices:
                         if priority_id in v.id.lower():
                             self.engine.setProperty('voice', v.id)
                             # print(f"🗣️  Voix prioritaire sélectionnée : {v.id}")
                             return

            for v in voices:
                # Check ID and languages list
                if language.lower() in v.id.lower():
                    selected_voice = v.id
                    break
                
                # Check languages attribute if available
                if hasattr(v, 'languages') and v.languages:
                    for lang in v.languages:
                        # lang might be bytes or str depending on engine
                        if hasattr(lang, 'decode'):
                            lang = lang.decode('utf-8')
                        
                        if language.lower() in lang.lower():
                            selected_voice = v.id
                            break
                
                # Check name
                if language.lower() in v.name.lower():
                    selected_voice = v.id
                    break
            
            if selected_voice:
                self.engine.setProperty('voice', selected_voice)
                # print(f"🗣️  Voix sélectionnée : {selected_voice}")
        except Exception as e:
            print(f"⚠️  Erreur sélection voix : {e}")
    
    def _speech_worker(self):
        """Worker thread for processing speech queue."""
        while not self.should_stop:
            try:
                text = self.speech_queue.get(timeout=0.1)
                if text:
                    self.is_speaking = True
                    print(f"🗣️  {text}")
                    
                    if not self.silent_mode:
                        self.engine.say(text)
                        self.engine.runAndWait()
                    
                    self.is_speaking = False
                    self.speech_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ TTS Error: {e}")
                self.is_speaking = False
    
    def speak(self, text: str, wait: bool = False):
        """
        Speak the given text.
        
        Args:
            text: Text to speak
            wait: If True, wait for speech to complete
        """
        if not text:
            return
        
        self.speech_queue.put(text)
        
        if wait:
            self.speech_queue.join()
    
    def speak_now(self, text: str):
        """
        Speak immediately, bypassing the queue.
        
        Args:
            text: Text to speak
        """
        print(f"🗣️  {text}")
        
        if not self.silent_mode:
            self.engine.say(text)
            self.engine.runAndWait()
    
    def stop(self):
        """Stop speaking and clear the queue."""
        # Clear queue
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
                self.speech_queue.task_done()
            except queue.Empty:
                break
        
        # Stop engine
        try:
            self.engine.stop()
        except:
            pass
    
    def shutdown(self):
        """Shutdown the TTS engine."""
        self.should_stop = True
        self.stop()
        if self.speech_thread.is_alive():
            self.speech_thread.join(timeout=1)
    
    def set_rate(self, rate: int):
        """Set speech rate."""
        self.rate = rate
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume level (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        self.engine.setProperty('volume', self.volume)
    
    def set_voice(self, voice_id: str):
        """Set voice by ID."""
        self.voice = voice_id
        self.engine.setProperty('voice', voice_id)
    
    def get_available_voices(self):
        """Get list of available voices."""
        voices = self.engine.getProperty('voices')
        return [(v.id, v.name, v.languages) for v in voices]
    
    def list_voices(self):
        """Print available voices."""
        voices = self.get_available_voices()
        print("\n📢 Available voices:")
        for i, (voice_id, name, languages) in enumerate(voices, 1):
            print(f"  {i}. {name}")
            print(f"     ID: {voice_id}")
            print(f"     Languages: {languages}")
