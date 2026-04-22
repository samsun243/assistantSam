class Backtester:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.position = 0  # Amount of asset held
        self.trades = []

    def run(self, df, strategy_engine):
        """
        Run backtest on a DataFrame with applied indicators.
        """
        df = strategy_engine.apply_indicators(df)
        
        for i in range(len(df)):
            if i < 30: continue # Skip first 30 rows to let indicators stabilize
            
            current_row = df.iloc[:i+1]
            signal = strategy_engine.generate_signal(current_row)
            price = df.iloc[i]['close']
            timestamp = df.iloc[i]['timestamp']

            if signal == "BUY" and self.position == 0:
                # Buy all-in for simplicity
                self.position = self.balance / price
                self.balance = 0
                self.trades.append({'type': 'BUY', 'price': price, 'timestamp': timestamp})
                print(f"[{timestamp}] 🟢 BUY at {price:.2f}")

            elif signal == "SELL" and self.position > 0:
                # Sell everything
                self.balance = self.position * price
                self.position = 0
                self.trades.append({'type': 'SELL', 'price': price, 'timestamp': timestamp})
                print(f"[{timestamp}] 🔴 SELL at {price:.2f} | Balance: {self.balance:.2f}")

        # Final evaluation
        final_value = self.balance + (self.position * df.iloc[-1]['close'])
        total_return = (final_value - self.initial_balance) / self.initial_balance * 100
        
        print("\n" + "="*30)
        print(f"📈 BACKTEST RESULTS")
        print(f"Starting Balance: {self.initial_balance:.2f} USDT")
        print(f"Ending Value: {final_value:.2f} USDT")
        print(f"Total Return: {total_return:.2f}%")
        print(f"Total Trades: {len(self.trades)}")
        print("="*30)
        
        return final_value, total_return
