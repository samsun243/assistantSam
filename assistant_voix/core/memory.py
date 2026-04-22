import sqlite3
import time
import os
from pathlib import Path

class SamMemory:
    def __init__(self, db_path="data/sam_memory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialise la base de données de mémoire."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table pour les faits sur l'utilisateur (Prénoms, préférences, etc.)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                fact TEXT,
                importance INTEGER DEFAULT 1,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table pour le contexte court terme (Derniers échanges)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def store_fact(self, category, fact, importance=1):
        """Mémorise un fait sur l'utilisateur."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO user_facts (category, fact, importance) VALUES (?, ?, ?)", 
                       (category, fact, importance))
        conn.commit()
        conn.close()

    def get_related_facts(self, query):
        """Récupère les faits liés à une recherche (simple recherche textuelle pour l'instant)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT fact FROM user_facts WHERE fact LIKE ? ORDER BY importance DESC LIMIT 5", 
                       (f'%{query}%',))
        facts = [row[0] for row in cursor.fetchall()]
        conn.close()
        return facts

    def add_to_history(self, role, content):
        """Ajoute un message à l'historique de conversation."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO conversation_history (role, content) VALUES (?, ?)", (role, content))
        # On garde seulement les 20 derniers messages pour le contexte direct
        cursor.execute("DELETE FROM conversation_history WHERE id NOT IN (SELECT id FROM conversation_history ORDER BY id DESC LIMIT 20)")
        conn.commit()
        conn.close()

    def get_recent_context(self):
        """Récupère les derniers échanges pour alimenter le LLM."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT role, content FROM conversation_history ORDER BY id ASC")
        history = [{"role": row[0], "content": row[1]} for row in cursor.fetchall()]
        conn.close()
        return history
