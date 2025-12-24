import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import datetime

class MovingAverageCrossoverStrategy:
    """
    Simple Moving Average Crossover Strategy
    - Buy signal: When short-term MA crosses above long-term MA
    - Sell signal: When short-term MA crosses below long-term MA
    """
    
    def __init__(self, short_window: int = 50, long_window: int = 200, initial_capital: float = 100000):
        self.short_window = short_window
        self.long_window = long_window
        self.initial_capital = initial_capital
    
    def calculate_moving_averages(self, data: List[Dict]) -> pd.DataFrame:
        """Calculate short-term and long-term moving averages"""
        # Convert to DataFrame
        df = pd.DataFrame(data)
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.sort_values('datetime')
        
        # Convert decimal/string to float
        for col in ['open', 'high', 'low', 'close']:
            df[col] = df[col].astype(float)
        
        # Calculate moving averages
        df['short_ma'] = df['close'].rolling(window=self.short_window).mean()
        df['long_ma'] = df['close'].rolling(window=self.long_window).mean()
        
        return df
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate buy/sell signals based on MA crossover"""
        # Initialize signal column
        df['signal'] = 0
        df['position'] = 0
        
        # Generate signals
        # Buy signal (1) when short MA crosses above long MA
        # Sell signal (-1) when short MA crosses below long MA
        for i in range(1, len(df)):
            if pd.notna(df['short_ma'].iloc[i]) and pd.notna(df['long_ma'].iloc[i]):
                # Crossover up - Buy signal
                if (df['short_ma'].iloc[i] > df['long_ma'].iloc[i] and 
                    df['short_ma'].iloc[i-1] <= df['long_ma'].iloc[i-1]):
                    df.loc[df.index[i], 'signal'] = 1
                    df.loc[df.index[i], 'position'] = 1
                # Crossover down - Sell signal
                elif (df['short_ma'].iloc[i] < df['long_ma'].iloc[i] and 
                      df['short_ma'].iloc[i-1] >= df['long_ma'].iloc[i-1]):
                    df.loc[df.index[i], 'signal'] = -1
                    df.loc[df.index[i], 'position'] = -1
                # Hold previous position
                else:
                    df.loc[df.index[i], 'position'] = df['position'].iloc[i-1]
        
        return df
    
    def calculate_performance(self, data: List[Dict]) -> Dict:
        """Calculate strategy performance metrics"""
        # Calculate moving averages and generate signals
        df = self.calculate_moving_averages(data)
        df = self.generate_signals(df)
        
        # Filter out rows with NaN values in MA calculations
        df_valid = df[df['long_ma'].notna()].copy()
        
        if len(df_valid) == 0:
            return self._empty_performance()
        
        # Calculate returns
        df_valid['returns'] = df_valid['close'].pct_change()
        df_valid['strategy_returns'] = df_valid['position'].shift(1) * df_valid['returns']
        
        # Calculate cumulative returns
        df_valid['cumulative_returns'] = (1 + df_valid['strategy_returns']).cumprod()
        
        # Calculate capital
        capital = self.initial_capital
        df_valid['capital'] = capital * df_valid['cumulative_returns']
        
        # Get signals list
        signals_list = []
        buy_signals = 0
        sell_signals = 0
        
        for idx, row in df_valid.iterrows():
            if row['signal'] != 0:
                signal_dict = {
                    'datetime': row['datetime'].isoformat(),
                    'signal_type': 'BUY' if row['signal'] == 1 else 'SELL',
                    'price': float(row['close']),
                    'short_ma': float(row['short_ma']),
                    'long_ma': float(row['long_ma'])
                }
                signals_list.append(signal_dict)
                
                if row['signal'] == 1:
                    buy_signals += 1
                else:
                    sell_signals += 1
        
        # Calculate trade statistics
        trades = self._calculate_trades(df_valid)
        
        final_capital = df_valid['capital'].iloc[-1] if len(df_valid) > 0 else capital
        total_return = ((final_capital - capital) / capital) * 100
        
        return {
            'total_signals': buy_signals + sell_signals,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'initial_capital': capital,
            'final_capital': float(final_capital),
            'total_return_percentage': float(total_return),
            'total_trades': trades['total_trades'],
            'profitable_trades': trades['profitable_trades'],
            'losing_trades': trades['losing_trades'],
            'win_rate_percentage': trades['win_rate'],
            'signals': signals_list
        }
    
    def _calculate_trades(self, df: pd.DataFrame) -> Dict:
        """Calculate trade-level statistics"""
        trades = []
        entry_price = None
        entry_type = None
        
        for idx, row in df.iterrows():
            if row['signal'] == 1 and entry_price is None:  # Buy signal
                entry_price = row['close']
                entry_type = 'BUY'
            elif row['signal'] == -1 and entry_price is not None:  # Sell signal
                exit_price = row['close']
                profit = exit_price - entry_price if entry_type == 'BUY' else entry_price - exit_price
                trades.append(profit)
                entry_price = None
                entry_type = None
        
        total_trades = len(trades)
        profitable_trades = sum(1 for t in trades if t > 0)
        losing_trades = sum(1 for t in trades if t < 0)
        win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'total_trades': total_trades,
            'profitable_trades': profitable_trades,
            'losing_trades': losing_trades,
            'win_rate': float(win_rate)
        }
    
    def _empty_performance(self) -> Dict:
        """Return empty performance metrics when no valid data"""
        return {
            'total_signals': 0,
            'buy_signals': 0,
            'sell_signals': 0,
            'initial_capital': self.initial_capital,
            'final_capital': self.initial_capital,
            'total_return_percentage': 0.0,
            'total_trades': 0,
            'profitable_trades': 0,
            'losing_trades': 0,
            'win_rate_percentage': 0.0,
            'signals': []
        }
