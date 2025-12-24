import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from app.strategy import MovingAverageCrossoverStrategy

class TestMovingAverageCalculations(unittest.TestCase):
    """Test moving average calculations in the trading strategy"""
    
    def setUp(self):
        """Set up test data"""
        self.strategy = MovingAverageCrossoverStrategy(short_window=5, long_window=10)
        
        # Create sample data
        base_date = datetime(2023, 1, 1)
        self.sample_data = []
        
        # Create 20 days of data with a simple price trend
        for i in range(20):
            self.sample_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': 100 + i,
                'high': 105 + i,
                'low': 95 + i,
                'close': 100 + i,
                'volume': 1000000
            })
    
    def test_moving_average_calculation(self):
        """Test that moving averages are calculated correctly"""
        df = self.strategy.calculate_moving_averages(self.sample_data)
        
        # Check that MA columns exist
        self.assertIn('short_ma', df.columns)
        self.assertIn('long_ma', df.columns)
        
        # Check that first values are NaN (not enough data)
        self.assertTrue(pd.isna(df['short_ma'].iloc[0]))
        self.assertTrue(pd.isna(df['long_ma'].iloc[0]))
        
        # Check that MA values are calculated after sufficient data
        self.assertFalse(pd.isna(df['short_ma'].iloc[4]))  # 5-day MA
        self.assertFalse(pd.isna(df['long_ma'].iloc[9]))   # 10-day MA
    
    def test_short_ma_values(self):
        """Test correctness of short-term moving average values"""
        df = self.strategy.calculate_moving_averages(self.sample_data)
        
        # Manually calculate 5-day MA for day 4 (0-indexed)
        expected_ma = sum([100 + i for i in range(5)]) / 5
        actual_ma = df['short_ma'].iloc[4]
        
        self.assertAlmostEqual(actual_ma, expected_ma, places=2)
    
    def test_long_ma_values(self):
        """Test correctness of long-term moving average values"""
        df = self.strategy.calculate_moving_averages(self.sample_data)
        
        # Manually calculate 10-day MA for day 9 (0-indexed)
        expected_ma = sum([100 + i for i in range(10)]) / 10
        actual_ma = df['long_ma'].iloc[9]
        
        self.assertAlmostEqual(actual_ma, expected_ma, places=2)
    
    def test_ma_with_constant_prices(self):
        """Test moving averages with constant prices"""
        constant_data = []
        base_date = datetime(2023, 1, 1)
        constant_price = 100.0
        
        for i in range(20):
            constant_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': constant_price,
                'high': constant_price,
                'low': constant_price,
                'close': constant_price,
                'volume': 1000000
            })
        
        df = self.strategy.calculate_moving_averages(constant_data)
        
        # All MA values should equal the constant price (where not NaN)
        self.assertAlmostEqual(df['short_ma'].iloc[4], constant_price, places=2)
        self.assertAlmostEqual(df['long_ma'].iloc[9], constant_price, places=2)
    
    def test_ma_window_sizes(self):
        """Test different window sizes"""
        strategy_small = MovingAverageCrossoverStrategy(short_window=3, long_window=7)
        df = strategy_small.calculate_moving_averages(self.sample_data)
        
        # Short MA should be available from index 2 (3rd row)
        self.assertFalse(pd.isna(df['short_ma'].iloc[2]))
        # Long MA should be available from index 6 (7th row)
        self.assertFalse(pd.isna(df['long_ma'].iloc[6]))
    
    def test_signal_generation_buy(self):
        """Test that buy signals are generated correctly"""
        # Create data where short MA will cross above long MA
        uptrend_data = []
        base_date = datetime(2023, 1, 1)
        
        # First 15 days: downtrend (short MA below long MA)
        for i in range(15):
            uptrend_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': 120 - i,
                'high': 125 - i,
                'low': 115 - i,
                'close': 120 - i,
                'volume': 1000000
            })
        
        # Next 15 days: strong uptrend (short MA crosses above long MA)
        for i in range(15):
            uptrend_data.append({
                'datetime': base_date + timedelta(days=15 + i),
                'open': 105 + i * 2,
                'high': 110 + i * 2,
                'low': 100 + i * 2,
                'close': 105 + i * 2,
                'volume': 1000000
            })
        
        df = self.strategy.calculate_moving_averages(uptrend_data)
        df = self.strategy.generate_signals(df)
        
        # Check that at least one buy signal is generated
        buy_signals = df[df['signal'] == 1]
        self.assertGreater(len(buy_signals), 0, "Expected at least one buy signal")
    
    def test_signal_generation_sell(self):
        """Test that sell signals are generated correctly"""
        # Create data where short MA will cross below long MA
        downtrend_data = []
        base_date = datetime(2023, 1, 1)
        
        # First 15 days: uptrend (short MA above long MA)
        for i in range(15):
            downtrend_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': 100 + i * 2,
                'high': 105 + i * 2,
                'low': 95 + i * 2,
                'close': 100 + i * 2,
                'volume': 1000000
            })
        
        # Next 15 days: strong downtrend (short MA crosses below long MA)
        for i in range(15):
            downtrend_data.append({
                'datetime': base_date + timedelta(days=15 + i),
                'open': 130 - i * 2,
                'high': 135 - i * 2,
                'low': 125 - i * 2,
                'close': 130 - i * 2,
                'volume': 1000000
            })
        
        df = self.strategy.calculate_moving_averages(downtrend_data)
        df = self.strategy.generate_signals(df)
        
        # Check that at least one sell signal is generated
        sell_signals = df[df['signal'] == -1]
        self.assertGreater(len(sell_signals), 0, "Expected at least one sell signal")
    
    def test_performance_calculation(self):
        """Test that performance metrics are calculated"""
        performance = self.strategy.calculate_performance(self.sample_data)
        
        # Check that all required fields are present
        self.assertIn('total_signals', performance)
        self.assertIn('buy_signals', performance)
        self.assertIn('sell_signals', performance)
        self.assertIn('initial_capital', performance)
        self.assertIn('final_capital', performance)
        self.assertIn('total_return_percentage', performance)
        self.assertIn('total_trades', performance)
        self.assertIn('profitable_trades', performance)
        self.assertIn('losing_trades', performance)
        self.assertIn('win_rate_percentage', performance)
        self.assertIn('signals', performance)
        
        # Check that values are of correct type
        self.assertIsInstance(performance['total_signals'], int)
        self.assertIsInstance(performance['buy_signals'], int)
        self.assertIsInstance(performance['sell_signals'], int)
        self.assertIsInstance(performance['initial_capital'], (int, float))
        self.assertIsInstance(performance['final_capital'], (int, float))
        self.assertIsInstance(performance['total_return_percentage'], (int, float))
        self.assertIsInstance(performance['signals'], list)
    
    def test_performance_with_insufficient_data(self):
        """Test performance calculation with insufficient data"""
        small_data = self.sample_data[:5]  # Less than long window
        strategy = MovingAverageCrossoverStrategy(short_window=5, long_window=10)
        performance = strategy.calculate_performance(small_data)
        
        # Should return empty/zero performance
        self.assertEqual(performance['total_signals'], 0)
    
    def test_signal_list_structure(self):
        """Test that signal list has correct structure"""
        # Create data that will generate signals
        trend_data = []
        base_date = datetime(2023, 1, 1)
        
        for i in range(30):
            price = 100 + i if i < 15 else 115 - (i - 15)
            trend_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': price,
                'high': price + 2,
                'low': price - 2,
                'close': price,
                'volume': 1000000
            })
        
        performance = self.strategy.calculate_performance(trend_data)
        
        if len(performance['signals']) > 0:
            signal = performance['signals'][0]
            # Check signal structure
            self.assertIn('datetime', signal)
            self.assertIn('signal_type', signal)
            self.assertIn('price', signal)
            self.assertIn('short_ma', signal)
            self.assertIn('long_ma', signal)
            self.assertIn(signal['signal_type'], ['BUY', 'SELL'])

    def test_empty_performance(self):
        """Test _empty_performance method"""
        empty_perf = self.strategy._empty_performance()
        self.assertEqual(empty_perf['total_signals'], 0)
        self.assertEqual(empty_perf['buy_signals'], 0)
        self.assertEqual(empty_perf['sell_signals'], 0)
        self.assertEqual(empty_perf['total_trades'], 0)
        self.assertEqual(empty_perf['signals'], [])
    
    def test_calculate_trades_with_buy_sell_cycle(self):
        """Test trade calculation with complete buy-sell cycle"""
        # Create data that produces a complete trade cycle
        trend_data = []
        base_date = datetime(2023, 1, 1)
        
        # Create 60 days of data with clear trend changes
        for i in range(20):
            trend_data.append({
                'datetime': base_date + timedelta(days=i),
                'open': 100.0, 'high': 105.0, 'low': 95.0, 'close': 100.0, 'volume': 1000
            })
        for i in range(20):
            trend_data.append({
                'datetime': base_date + timedelta(days=20 + i),
                'open': 100 + i * 2, 'high': 105 + i * 2, 'low': 95 + i * 2, 'close': 100 + i * 2, 'volume': 1000
            })
        for i in range(20):
            trend_data.append({
                'datetime': base_date + timedelta(days=40 + i),
                'open': 140 - i * 2, 'high': 145 - i * 2, 'low': 135 - i * 2, 'close': 140 - i * 2, 'volume': 1000
            })
        
        performance = self.strategy.calculate_performance(trend_data)
        self.assertIsInstance(performance['total_trades'], int)
        self.assertIsInstance(performance['profitable_trades'], int)
        self.assertIsInstance(performance['losing_trades'], int)

if __name__ == '__main__':
    unittest.main()
