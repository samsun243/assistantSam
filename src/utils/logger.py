import datetime
import os
from pathlib import Path

class Logger:
    LOG_FILE = "/home/samson/argentIA/data/logs/trading.log"

    @staticmethod
    def _write_to_file(level, message, icon=""):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {icon} {level}: {message}\n"
        
        try:
            # S'assurer que le dossier existe
            os.makedirs(os.path.dirname(Logger.LOG_FILE), exist_ok=True)
            with open(Logger.LOG_FILE, "a", encoding="utf-8") as f:
                f.write(log_entry)
        except Exception as e:
            print(f"⚠️ Erreur écriture log: {e}")

    @staticmethod
    def info(message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ℹ️ INFO: {message}")
        Logger._write_to_file("INFO", message, "ℹ️")

    @staticmethod
    def success(message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ✅ SUCCESS: {message}")
        Logger._write_to_file("SUCCESS", message, "✅")

    @staticmethod
    def error(message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ❌ ERROR: {message}")
        Logger._write_to_file("ERROR", message, "❌")

    @staticmethod
    def warning(message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ⚠️ WARNING: {message}")
        Logger._write_to_file("WARNING", message, "⚠️")

    @staticmethod
    def trade(message, trade_type="INFO"):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        icon = "🟢" if trade_type == "BUY" else "🔴" if trade_type == "SELL" else "🔵"
        print(f"[{timestamp}] {icon} {trade_type}: {message}")
        Logger._write_to_file(trade_type, message, icon)
