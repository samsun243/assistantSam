import os

# Correctif critique pour le chargement d'OpenBLAS (empêche l'import de Pandas de figer)
os.environ["OPENBLAS_CORETYPE"] = "x86_64"

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import uvicorn
from src.execution.binance_executor import BinanceExecutor
from src.execution.risk_manager import RiskManager
from src.utils.notifier import TelegramNotifier
from src.utils.config import Config
from src.utils.logger import Logger

app = FastAPI(title="argentIA TradingView Webhook")
executor = None
notifier = None
risk_manager = None

def get_services():
    """Initialisation tardive des services."""
    global executor, notifier, risk_manager
    if executor is None:
        executor = BinanceExecutor()
    if notifier is None:
        notifier = TelegramNotifier()
    if risk_manager is None:
        risk_manager = RiskManager()
    return executor, notifier, risk_manager

class Signal(BaseModel):
    symbol: str
    action: str  # 'buy', 'sell', 'close'
    volume: float = 0.1
    sl: Optional[float] = None
    tp: Optional[float] = None
    atr: Optional[float] = None  # Optionnel: envoyé par TradingView
    secret: str

def process_signal(signal: Signal):
    """Traitement du signal avec risque dynamique et notifications."""
    executor, notifier, risk_manager = get_services()
    try:
        if signal.action == 'close':
            Logger.info(f"Fermeture des positions détectée pour {signal.symbol} (à adapter pour Binance).")
            notifier.send_message(f"🏁 Action 'close' reçue sur {signal.symbol}")
        else:
            # Calcul dynamique des niveaux de sortie si non fournis
            sl = signal.sl
            tp = signal.tp
            if not sl or not tp:
                # Utilisation de ccxt pour récupérer le ticker
                ticker = executor.exchange.fetch_ticker(signal.symbol)
                entry_price = ticker['ask'] if signal.action == 'buy' else ticker['bid']
                
                sl, tp = risk_manager.get_exit_levels(
                    entry_price=entry_price,
                    side=signal.action.upper(),
                    atr=signal.atr
                )

            result = executor.execute_order(
                symbol=signal.symbol,
                order_type=signal.action,
                volume=signal.volume,
                stop_loss=sl,
                take_profit=tp
            )
            
            if result:
                notifier.notify_trade(
                    symbol=signal.symbol,
                    action=signal.action,
                    volume=signal.volume,
                    price=result.price
                )
    except Exception as e:
        Logger.error(f"Erreur lors du traitement du signal: {e}")
        notifier.notify_error(str(e))

@app.post("/webhook")
async def handle_webhook(signal: Signal, background_tasks: BackgroundTasks):
    config = Config()
    
    # Validation du jeton secret
    if signal.secret != config.WEBHOOK_SECRET:
        Logger.warning(f"Tentative d'accès non autorisée avec le secret: {signal.secret}")
        raise HTTPException(status_code=401, detail="Non autorisé")

    Logger.info(f"Signal reçu: {signal.action} sur {signal.symbol} (volume: {signal.volume})")
    
    # Ajouter le traitement à la file d'attente en arrière-plan
    background_tasks.add_task(process_signal, signal)
    
    return {"status": "success", "message": "Signal reçu et en cours de traitement"}

def start_server():
    config = Config()
    get_services() # Initialiser les services au démarrage du serveur
    Logger.info(f"Démarrage du serveur Webhook sur {config.WEBHOOK_HOST}:{config.WEBHOOK_PORT}")
    uvicorn.run(app, host=config.WEBHOOK_HOST, port=config.WEBHOOK_PORT)

if __name__ == "__main__":
    start_server()
