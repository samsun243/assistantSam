# 🚀 Argent IA - AI Trading Agent

A powerful, modular AI trading agent for Binance.

## Features
- **Data Management**: Fetch historical and real-time market data via CCXT.
- **Strategy Engine**: Advanced Technical Analysis using `pandas_ta` (RSI, MACD, Bollinger Bands).
- **Backtester**: Simulate strategies on historical data before live trading.
- **Risk Management**: Flexible position sizing and safety mechanisms (planned).

## Setup
1. Clone the repository.
2. Create a virtual environment: `python3 -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and add your Binance API keys.
   ```bash
   cp .env.example .env
   ```

## Usage
To run a sample backtest (no API keys required for public historical data):
```bash
python main.py
```

## Security
> [!WARNING]
> Never share your `.env` file or commit it to version control. It contains your private API keys.
