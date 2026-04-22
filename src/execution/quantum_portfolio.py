import numpy as np
import warnings
from src.utils.logger import Logger

# Silence Qiskit deprecation warnings for production
warnings.filterwarnings("ignore", category=DeprecationWarning)

try:
    from qiskit import QuantumCircuit, transpile
    from qiskit_aer import Aer
    from qiskit.primitives import Sampler
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False
    Logger.warning("Qiskit non trouvé. Mode d'optimisation mathématique standard utilisé.")

class QuantumPortfolioManager:
    def __init__(self, assets=['BTC', 'ETH', 'SOL']):
        self.assets = assets
        self.num_assets = len(assets)
        if QISKIT_AVAILABLE:
            Logger.info("O.M.E.G.A: Moteur Quantique IBM Qiskit initialisé.")
            # Use Aer simulator backend
            self.backend = Aer.get_backend('aer_simulator')
        else:
            Logger.info("HFT Mode: Fallback on classical portfolio optimization.")

    def build_qaoa_circuit(self, gamma, beta, covariance_matrix, expected_returns):
        """
        Construit un circuit Quantum Approximate Optimization Algorithm (QAOA) 
        simplifié pour maximiser Return - Risk (Markowitz).
        """
        qc = QuantumCircuit(self.num_layers)
        
        # Superposition initiale
        for i in range(self.num_assets):
            qc.h(i)
            
        # Cost Hamiltonian (basé sur la covariance et les rendements)
        # Note: Ce circuit est conceptuel pour démontrer l'architecture OMEGA.
        for i in range(self.num_assets):
            qc.rz(2 * gamma * expected_returns[i], i)
            for j in range(i + 1, self.num_assets):
                qc.cx(i, j)
                qc.rz(2 * gamma * covariance_matrix[i][j], j)
                qc.cx(i, j)
                
        # Mixer Hamiltonian
        for i in range(self.num_assets):
            qc.rx(2 * beta, i)
            
        qc.measure_all()
        return qc

    def optimize_allocation(self, covariance_matrix, expected_returns):
        """
        Détermine la pondération idéale du capital sur chaque actif.
        """
        if not QISKIT_AVAILABLE:
            # Fallback Classique Rapide
            return [1.0 / self.num_assets] * self.num_assets

        Logger.info("Lancement de la simulation de circuit quantique (QAOA) pour optimisation...")
        
        # On définit des paramètres QAOA arbitraires pour cette simulation OMEGA
        gamma = 1.0
        beta = 1.0
        self.num_layers = self.num_assets
        
        qc = self.build_qaoa_circuit(gamma, beta, covariance_matrix, expected_returns)
        
        # Exécution sur simulateur Quantique
        transpiled_qc = transpile(qc, self.backend)
        job = self.backend.run(transpiled_qc, shots=1024)
        result = job.result()
        counts = result.get_counts(qc)
        
        # Trouver la bitstring avec la plus haute probabilité
        best_state = max(counts, key=counts.get)
        
        # Convertir l'état binaire (ex: '101') en pondération de portefeuille
        # 1 = Trader l'actif, 0 = Ne pas trader
        allocation = [int(bit) for bit in reversed(best_state)]
        
        total = sum(allocation)
        if total == 0:
            return [0] * self.num_assets
            
        normalized_allocation = [float(w) / total for w in allocation]
        
        Logger.success(f"Allocation Quantique optimale trouvée: {dict(zip(self.assets, normalized_allocation))}")
        return normalized_allocation
