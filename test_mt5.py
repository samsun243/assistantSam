from mt5linux import MetaTrader5
import time

print("--- DIAGNOSTIC PONT MT5 ---")
try:
    print("1. Tentative de création de l'objet MetaTrader5...")
    mt5 = MetaTrader5()
    print("2. Objet créé. Tentative d'initialisation (connect to RPYC)...")
    if mt5.initialize():
        print("3. SUCCÈS : Connecté au pont MT5 !")
        print(f"Version MT5: {mt5.version()}")
        mt5.shutdown()
    else:
        print(f"4. ÉCHEC : mt5.initialize() a renvoyé False. Erreur: {mt5.last_error()}")
except Exception as e:
    print(f"5. ERREUR CRITIQUE : {e}")
