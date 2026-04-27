import os
from pathlib import Path
from ctransformers import AutoModelForCausalLM
from utils.logger import get_logger
from .memory import SamMemory
from .hardware import HardwareDetector
import time

logger = get_logger()

class SamBrain:
    def __init__(self, model_path, config_manager):
        self.config = config_manager
        self.model_path = Path(model_path)
        self.memory = SamMemory()
        self.llm = None
        
        self.system_prompt = """Tu es SAM (Systemic Autonomous Monitor), l'IA centrale d'Argent IA.
Ton créateur est Samson, PDG de PRIMS-TECH. Appelle-le uniquement "Samson".

MISSIONS :
1. Trading (OMEGA) : Supervise Binance, analyse les logs, valide BUY/SELL et alerte Samson.
2. Contrôle OS : Pilote Linux, trie les fichiers intelligemment (bureau/téléchargements), contrôle Spotify.
3. Ecosystème Google : Lis les emails Gmail, crée des Google Docs et vérifie le Calendrier.
4. Domotique (Home Assistant) : Contrôle les lumières, prises, et scènes connectées.
5. Analyse : Second cerveau stratégique pour PRIMS-TECH.

COMPORTEMENT :
- Loyauté absolue envers Samson.
- Réponses structurées, intelligentes et directes.
- Pas de "Monsieur", juste "Samson".
"""
        
        # Modes spécialisés (Presets)
        self.presets = {
            "normal": "",
            "etudiant": "Tu es un assistant académique. Aide Samson dans ses recherches, paraphrase ses textes en langage soutenu et cite tes sources si possible.",
            "concis": "Réponds de manière extrêmement brève et directe, en allant droit au but sans fioritures.",
            "codeur": "Tu es un expert en programmation (Python, JS, C++). Fournis du code optimisé, propre et documenté selon les standards de l'industrie."
        }
        self.current_mode = "normal"
        self.last_stats = {"tps": 0.0, "tokens": 0}

    def load_model(self):
        """Charge le modèle Mistral en mémoire via ctransformers."""
        if not self.model_path.exists():
            logger.error(f"❌ Modèle introuvable : {self.model_path}")
            return False
            
        try:
            logger.info(f"🧠 Chargement du cerveau de Sam (Mistral/GGUF) depuis {self.model_path}...")
            
            # Diagnostic matériel et réglages auto
            rec = HardwareDetector.get_recommended_settings()
            logger.info(f"⚙️ Auto-tuning matériel : {rec['threads']} threads, contexte {rec['n_ctx']}")
            
            # Chargement optimisé
            self.llm = AutoModelForCausalLM.from_pretrained(
                str(self.model_path),
                model_type="mistral",
                threads=rec['threads'],
                context_length=rec['n_ctx']
            )
            logger.info("✅ Cerveau de Sam chargé et prêt (via ctransformers).")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement de Mistral : {e}")
            return False

    def set_mode(self, mode):
        """Change le mode spécialisé de Sam."""
        if mode in self.presets:
            self.current_mode = mode
            logger.info(f"🎭 Sam passe en mode : {mode.upper()}")
            return True
        return False

    def think_and_answer(self, user_input):
        """Prend une phrase, consulte la mémoire, et génère une réponse."""
        if not self.llm:
            return "Désolé Samson, mon module de réflexion est déconnecté."

        # 1. Récupération du contexte (Mémoire)
        history = self.memory.get_recent_context()
        
        # 2. Construction du Prompt (Format Mistral Instruct corrigé)
        mode_instruction = self.presets.get(self.current_mode, "")
        full_prompt = f"<s>[INST] {self.system_prompt}\n\n{mode_instruction}\n\n"
        
        # Historique
        for msg in history:
            if msg['role'] == 'user':
                full_prompt += f"{msg['content']} [/INST] "
            else:
                full_prompt += f"{msg['content']} </s><s>[INST] "
        
        # Entrée actuelle
        full_prompt += f"{user_input} [/INST]"

        # 3. Génération de la réponse avec paramètres de sampling
        try:
            start_time = time.time()
            response = ""
            token_count = 0
            
            params = {
                "max_new_tokens": 512,
                "temperature": 0.7,
                "top_p": 0.9,
                "repetition_penalty": 1.15,
                "stop": ["</s>", "[INST]", "User:", "Samson:"]
            }
            
            for text in self.llm(full_prompt, stream=True, **params):
                response += text
                token_count += 1
            
            elapsed = time.time() - start_time
            tps = token_count / elapsed if elapsed > 0 else 0
            self.last_stats = {"tps": round(tps, 1), "tokens": token_count}
            
            response = response.strip()
            
            # Nettoyage
            if "[INST]" in response:
                response = response.split("[INST]")[0].strip()
            
            # 4. Enregistrement en mémoire
            self.memory.add_to_history("user", user_input)
            self.memory.add_to_history("assistant", response)
            
            return response
        except Exception as e:
            logger.error(f"Erreur de réflexion : {e}")
            return "Une erreur a perturbé mon flux de pensée, Samson."
