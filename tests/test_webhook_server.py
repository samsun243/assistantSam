import sys
from unittest.mock import MagicMock

# Mock dependencies before importing
mock_mt5 = MagicMock()
sys.modules["mt5linux"] = mock_mt5
sys.modules["mt5linux.MetaTrader5"] = mock_mt5
sys.modules["requests"] = MagicMock()
sys.modules["vaderSentiment"] = MagicMock()
sys.modules["vaderSentiment.vaderSentiment"] = MagicMock()

import pytest
from unittest.mock import patch
from src.execution.webhook_server import app, Signal
from fastapi.testclient import TestClient

client = TestClient(app)

def test_webhook_unauthorized():
    """Test que le webhook rejette les requêtes sans le bon secret."""
    response = client.post(
        "/webhook",
        json={
            "symbol": "EURUSD",
            "action": "buy",
            "volume": 0.1,
            "secret": "wrong_secret"
        }
    )
    assert response.status_code == 401

@patch("src.execution.webhook_server.executor")
def test_webhook_buy_signal(mock_executor):
    """Test que le webhook accepte un signal d'achat et appelle l'exécuteur."""
    # Mock Config.WEBHOOK_SECRET
    with patch("src.utils.config.Config.WEBHOOK_SECRET", "test_secret"):
        response = client.post(
            "/webhook",
            json={
                "symbol": "EURUSD",
                "action": "buy",
                "volume": 0.1,
                "secret": "test_secret"
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "success"

@patch("src.execution.webhook_server.executor")
def test_webhook_close_signal(mock_executor):
    """Test que le webhook accepte un signal de fermeture."""
    with patch("src.utils.config.Config.WEBHOOK_SECRET", "test_secret"):
        response = client.post(
            "/webhook",
            json={
                "symbol": "EURUSD",
                "action": "close",
                "secret": "test_secret"
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "success"
