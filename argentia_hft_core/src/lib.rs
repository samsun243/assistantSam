use pyo3::prelude::*;

/// Calcule la taille de position de manière ultra-rapide (HFT)
/// Prend en compte la balance, le prix, le risque et la volatilité (ATR)
#[pyfunction]
fn calculate_hft_position_size(balance: f64, price: f64, risk_pct: f64, volatility: f64) -> PyResult<f64> {
    // Calcul mathématique instantané en Rust
    let amount_to_risk = balance * risk_pct;
    // Si la volatilité est forte, la taille diminue pour protéger le capital
    let adjusted_price_risk = price * volatility;
    
    if adjusted_price_risk <= 0.0 {
        return Ok(0.0);
    }
    
    let position_size = amount_to_risk / adjusted_price_risk;
    Ok(position_size)
}

/// Identifie un momentum de carnet d'ordres (Microstructure) extrêmement rapidement
#[pyfunction]
fn check_orderbook_imbalance(bids_volume: f64, asks_volume: f64, threshold: f64) -> PyResult<bool> {
    let total = bids_volume + asks_volume;
    if total == 0.0 {
        return Ok(false);
    }
    
    let imbalance = (bids_volume - asks_volume) / total;
    Ok(imbalance.abs() > threshold)
}

/// Module Python `argentia_hft_core` implémenté en Rust.
#[pymodule]
fn argentia_hft_core(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(calculate_hft_position_size, m)?)?;
    m.add_function(wrap_pyfunction!(check_orderbook_imbalance, m)?)?;
    Ok(())
}
