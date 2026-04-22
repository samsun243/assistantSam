import os
import time
import threading
from pathlib import Path

class SupervisionManager:
    """Surveille les logs d'Omega et déclenche des alertes vocales via Sam."""
    
    def __init__(self, log_path, brain, tts_callback, logger):
        self.log_path = Path(log_path)
        self.brain = brain
        self.tts = tts_callback
        self.logger = logger
        self.running = False
        self.thread = None
        
        # Mots-clés déclencheurs d'alertes vocales
        self.trigger_keywords = ["BUY", "SELL", "SUCCESS", "ERROR", "WARNING", "Signal"]

    def start(self):
        """Lance la surveillance dans un thread séparé."""
        if self.running:
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._watch_logs, daemon=True)
        self.thread.start()
        self.logger.info(f"🔭 Supervision d'Omega démarrée sur {self.log_path}")

    def stop(self):
        """Arrête la surveillance."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        self.logger.info("🛑 Supervision d'Omega arrêtée.")

    def _watch_logs(self):
        """Boucle de surveillance (tail -f like)."""
        # Créer le dossier s'il n'existe pas
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            with open(self.log_path, "w") as f:
                f.write("")

        # Se placer à la fin du fichier
        with open(self.log_path, "r", encoding="utf-8") as f:
            f.seek(0, os.SEEK_END)
            
            while self.running:
                line = f.readline()
                if not line:
                    time.sleep(1) # Attendre de nouvelles lignes
                    continue
                
                # Analyser la ligne
                self._process_log_line(line.strip())

    def _process_log_line(self, line):
        """Détermine si une ligne mérite une intervention vocale de Sam."""
        if any(keyword in line for keyword in self.trigger_keywords):
            self.logger.info(f"🎯 Événement Omega détecté : {line}")
            
            # Demander au cerveau de Sam de préparer une annonce
            prompt = f"Voici un événement provenant du bot Omega : '{line}'. Peux-tu en faire un rapport vocal très court pour Monsieur ?"
            
            # Utiliser le cerveau pour générer la réponse
            # Note: think_and_answer enregistre aussi en mémoire
            response = self.brain.think_and_answer(prompt)
            
            # Parler
            self.tts(response)
