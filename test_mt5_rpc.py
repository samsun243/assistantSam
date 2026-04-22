try:
    import rpyc
    print("1. RPYC importé")
    conn = rpyc.classic.connect("127.0.0.1", 18812)
    print("2. Connexion RPYC réussie sur 127.0.0.1:18812")
    # Test d'exécution de code à distance
    rmt5 = conn.modules.MetaTrader5
    print("3. Module MetaTrader5 récupéré via RPYC")
    if rmt5.initialize():
        print("4. MT5 initialisé avec succès dans Wine !")
        print(f"Version: {rmt5.version()}")
        rmt5.shutdown()
    else:
        print(f"4. Échec initialisation MT5: {rmt5.last_error()}")
    conn.close()
except Exception as e:
    print(f"ERREUR: {e}")
