import sys
import os
from pathlib import Path

# Ajouter le chemin du projet
sys.path.insert(0, str(Path(__file__).parent))

from core.brain import SamBrain
from core import ConfigManager

def test_brain():
    print("🧪 Test du Cerveau de Sam...")
    config = ConfigManager()
    model_path = "/home/samson/argentIA/assistant_voix/model/Model_IA/mistral-7b-instruct-q4.gguf"
    
    brain = SamBrain(model_path, config)
    
    print(f"⏳ Chargement du modèle depuis {model_path}...")
    if brain.load_model():
        print("✅ Modèle chargé !")
        
        question = "Bonjour Sam, comment vas-tu aujourd'hui ?"
        print(f"\n👤 Utilisateur : {question}")
        
        response = brain.think_and_answer(question)
        print(f"\n🤖 Sam : {response}")
        
        question2 = "Peux-tu me rappeler ton nom ?"
        print(f"\n👤 Utilisateur : {question2}")
        
        response2 = brain.think_and_answer(question2)
        print(f"\n🤖 Sam : {response2}")
    else:
        print("❌ Échec du chargement du modèle.")

if __name__ == "__main__":
    test_brain()
