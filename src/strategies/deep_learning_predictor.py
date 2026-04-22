import torch
import torch.nn as nn
import numpy as np
from src.utils.logger import Logger

class LSTMPredictorModel(nn.Module):
    def __init__(self, input_size, hidden_size=64, num_layers=2):
        super(LSTMPredictorModel, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # Le LSTM prend en entrée une séquence temporelle
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=0.2)
        
        # Couche fully-connected pour la classification binaire (Hausse / Baisse)
        self.fc1 = nn.Linear(hidden_size, 32)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(32, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # x shape: (batch_size, sequence_length, input_size)
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        # Passage dans le LSTM
        out, _ = self.lstm(x, (h0, c0))
        
        # On ne garde que le dernier hidden state de la séquence
        out = out[:, -1, :] 
        
        # Passage dans le réseau dense
        out = self.fc1(out)
        out = self.relu(out)
        out = self.fc2(out)
        out = self.sigmoid(out) # Renvoie une probabilité entre 0 et 1
        
        return out

class DeepLearningPredictor:
    def __init__(self, input_features=5, sequence_length=10):
        """
        :param input_features: Nombre d'indicateurs (ex: Open, High, Low, Close, Volume, RSI, MACD)
        :param sequence_length: Nombre de bougies passées regardées pour une prédiction
        """
        self.input_features = input_features
        self.sequence_length = sequence_length
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.model = LSTMPredictorModel(input_size=input_features).to(self.device)
        self.is_trained = False
        
        Logger.info(f"O.M.E.G.A: Déploiement PyTorch LSTM sur le périphérique: {self.device}")

    def pad_or_truncate_sequence(self, sequence):
        """Assure que la séquence d'entrée a exactement la bonne longueur."""
        seq_len = len(sequence)
        if seq_len >= self.sequence_length:
            return sequence[-self.sequence_length:]
        else:
            # Remplissage par des zéros si données insuffisantes (padding basique)
            padding = np.zeros((self.sequence_length - seq_len, self.input_features))
            return np.vstack([padding, sequence])

    def predict_next_move(self, recent_data):
        """
        Prédit la probabilité que le prix monte à la bougie suivante.
        :param recent_data: Array numpy de shape (>=sequence_length, input_features)
        """
        if not self.is_trained:
            # Dans une implémentation réelle, on charge les poids d'un modèle pré-entraîné
            # self.model.load_state_dict(torch.load('model_weights.pth'))
            # Ici on bypass avec un avertissement pour le POC
            Logger.warning("LSTM non entraîné - La prédiction sera aléatoire. (God Mode Mock)")
            
        self.model.eval()
        
        processed_data = self.pad_or_truncate_sequence(recent_data)
        
        # Conversion en Tensor PyTorch avec shape correcte (1, seq_max, features)
        x_tensor = torch.tensor(processed_data, dtype=torch.float32).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            output = self.model(x_tensor)
            prob_bullish = output.item()
            
        Logger.info(f"O.M.E.G.A Oracle: Probabilité de Hausse = {prob_bullish*100:.2f}%")
        return prob_bullish  # > 0.5 signifie haussier, < 0.5 signifie baissier
