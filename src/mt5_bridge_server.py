import rpyc
import MetaTrader5 as mt5
from rpyc.utils.server import ThreadedServer
import sys

# Ce service expose le module MetaTrader5 via RPYC
class MT5Service(rpyc.Service):
    def exposed_get_mt5(self):
        return mt5
    
    # On peut aussi exposer les constantes si besoin
    def on_connect(self, conn):
        print("--- Connexion entrante depuis Linux ---")
        
    def on_disconnect(self, conn):
        print("--- Déconnexion du client Linux ---")

if __name__ == "__main__":
    print("==========================================")
    print("🚀 SERVEUR DE PONT MT5 (WINE -> LINUX)")
    print("Port: 18812")
    print("==========================================")
    
    # On autorise l'accès aux attributs pour que l'objet mt5 soit manipulable
    t = ThreadedServer(
        MT5Service, 
        port=18812, 
        protocol_config={
            "allow_all_attrs": True,
            "allow_public_attrs": True,
            "allow_pickle": True,
            "getattr": getattr,
            "setattr": setattr,
            "delattr": delattr
        }
    )
    t.start()
