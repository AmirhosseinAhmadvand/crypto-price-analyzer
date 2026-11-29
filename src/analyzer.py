"""
Module for analyzing cryptocurrency price trends.
Uses Moving Average, RSI, and Crossover Logic for trading signals.
"""

import pandas as pd
import numpy as np
from typing import Optional, Tuple


class CryptoAnalyzer:
    """Analyzes cryptocurrency price data and generates trading signals."""
    
    def __init__(self, short_window: int = 7, long_window: int = 14, rsi_period: int = 14):
        """
        Initialize analyzer with moving average windows and RSI period.
        
        Args:
            short_window: Short-term moving average period (days)
            long_window: Long-term moving average period (days)
            rsi_period: RSI calculation period (standard: 14)
        """
        self.short_window = short_window
        self.long_window = long_window
        self.rsi_period = rsi_period
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates short and long-term moving averages.
        
        Args:
            df: DataFrame with 'date' and 'price' columns
            
        Returns:
            DataFrame with added MA columns
        """
        if df.empty:
            return df
        
        df = df.copy()
        df['MA_short'] = df['price'].rolling(window=self.short_window).mean()
        df['MA_long'] = df['price'].rolling(window=self.long_window).mean()
        
        return df
    
    def calculate_rsi(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates Relative Strength Index (RSI).
        
        RSI Logic:
        - RSI < 30: Oversold (potential BUY)
        - RSI > 70: Overbought (potential SELL)
        - RSI 30-70: Neutral
        
        Args:
            df: DataFrame with 'price' column
            
        Returns:
            DataFrame with added 'RSI' column
        """
        if df.empty or len(df) < self.rsi_period + 1:
            df['RSI'] = np.nan
            return df
        
        df = df.copy()
        delta = df['price'].diff()
        
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        
        avg_gain = gain.rolling(window=self.rsi_period).mean()
        avg_loss = loss.rolling(window=self.rsi_period).mean()
        
        rs = avg_gain / avg_loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        return df
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on MA crossover + RSI.
        
        Signal Logic:
        - STRONG BUY: MA crossover (short > long) AND RSI < 30
        - BUY: MA crossover (short > long) OR RSI < 30
        - STRONG SELL: MA crossover (short < long) AND RSI > 70
        - SELL: MA crossover (short < long) OR RSI > 70
        - HOLD: No clear signal
        
        Args:
            df: DataFrame with MA and RSI columns
            
        Returns:
            DataFrame with added 'signal' column
        """
        if df.empty or 'MA_short' not in df.columns:
            return df
        
        df = df.copy()
        df['signal'] = 'HOLD'
        
        # Detect MA crossover (not just MA_short > MA_long)
        df['MA_crossover'] = False
        for i in range(1, len(df)):
            if pd.notna(df['MA_short'].iloc[i]) and pd.notna(df['MA_short'].iloc[i-1]):
                # Crossover: short MA crossed above long MA
                if df['MA_short'].iloc[i-1] <= df['MA_long'].iloc[i-1] and \
                   df['MA_short'].iloc[i] > df['MA_long'].iloc[i]:
                    df.loc[df.index[i], 'MA_crossover'] = True
                # Crossunder: short MA crossed below long MA
                elif df['MA_short'].iloc[i-1] >= df['MA_long'].iloc[i-1] and \
                     df['MA_short'].iloc[i] < df['MA_long'].iloc[i]:
                    df.loc[df.index[i], 'MA_crossover'] = True
        
        # Generate signals based on crossover + RSI
        for i in range(len(df)):
            if pd.isna(df['MA_short'].iloc[i]) or pd.isna(df['MA_long'].iloc[i]):
                df.loc[df.index[i], 'signal'] = 'HOLD'
                continue
            
            ma_bullish = df['MA_short'].iloc[i] > df['MA_long'].iloc[i]
            rsi = df['RSI'].iloc[i] if pd.notna(df['RSI'].iloc[i]) else 50
            crossover = df['MA_crossover'].iloc[i]
            
            # Strong signals (both indicators agree)
            if ma_bullish and rsi < 30:
                df.loc[df.index[i], 'signal'] = 'STRONG_BUY'
            elif not ma_bullish and rsi > 70:
                df.loc[df.index[i], 'signal'] = 'STRONG_SELL'
            # Normal signals (one indicator)
            elif ma_bullish or rsi < 30:
                df.loc[df.index[i], 'signal'] = 'BUY'
            elif not ma_bullish or rsi > 70:
                df.loc[df.index[i], 'signal'] = 'SELL'
            else:
                df.loc[df.index[i], 'signal'] = 'HOLD'
        
        return df
    
    def calculate_confidence(self, df: pd.DataFrame) -> int:
        """
        Calculates confidence level for the latest signal.
        
        Args:
            df: DataFrame with signal and indicator columns
            
        Returns:
            Confidence percentage (50-95)
        """
        if df.empty or len(df) < 2:
            return 50
        
        latest = df.iloc[-1]
        
        # Base confidence
        confidence = 50
        
        # Factor 1: Trend strength (MA difference)
        if pd.notna(latest.get('MA_short')) and pd.notna(latest.get('MA_long')):
            ma_diff = abs(latest['MA_short'] - latest['MA_long']) / latest['MA_long'] * 100
            confidence += min(20, int(ma_diff * 2))
        
        # Factor 2: RSI extremity
        if pd.notna(latest.get('RSI')):
            rsi = latest['RSI']
            if rsi < 30 or rsi > 70:
                confidence += 15  # Extreme RSI = higher confidence
            elif rsi < 40 or rsi > 60:
                confidence += 10
        
        # Factor 3: Crossover (recent signal = higher confidence)
        if latest.get('MA_crossover', False):
            confidence += 10
        
        return min(95, max(50, confidence))
    
    def get_latest_signal(self, df: pd.DataFrame) -> dict:
        """
        Gets the most recent trading signal with all indicators.
        
        Args:
            df: DataFrame with signal column
            
        Returns:
            Dictionary with latest signal info
        """
        if df.empty:
            return {
                'signal': 'NO_DATA',
                'price': None,
                'date': None,
                'trend': 'UNKNOWN',
                'rsi': None,
                'confidence': 50
            }
        
        latest = df.iloc[-1]
        
        # Calculate trend based on last 7 days
        if len(df) >= 7:
            price_7d_ago = df['price'].iloc[-7]
            price_now = df['price'].iloc[-1]
            trend_change = (price_now - price_7d_ago) / price_7d_ago * 100
            
            if trend_change > 2:
                trend = 'STRONG_UP'
            elif trend_change > 0:
                trend = 'UP'
            elif trend_change > -2:
                trend = 'DOWN'
            else:
                trend = 'STRONG_DOWN'
        else:
            trend = 'UNKNOWN'
        
        # Calculate confidence
        confidence = self.calculate_confidence(df)
        
        return {
            'signal': latest['signal'],
            'price': latest['price'],
            'date': latest['date'],
            'trend': trend,
            'rsi': latest.get('RSI'),
            'ma_short': latest.get('MA_short'),
            'ma_long': latest.get('MA_long'),
            'confidence': confidence
        }
    
    def analyze(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
        """
        Complete analysis pipeline.
        
        Args:
            df: Raw price DataFrame
            
        Returns:
            Tuple of (analyzed DataFrame, latest signal dict)
        """
        if df.empty:
            return df, {'signal': 'NO_DATA'}
        
        # Step 1: Calculate moving averages
        df = self.calculate_moving_averages(df)
        
        # Step 2: Calculate RSI
        df = self.calculate_rsi(df)
        
        # Step 3: Generate signals
        df = self.generate_signals(df)
        
        # Step 4: Get latest signal
        latest_signal = self.get_latest_signal(df)
        
        return df, latest_signal


# Quick test
if __name__ == "__main__":
    # Create sample data for testing
    dates = pd.date_range(start='2026-01-01', periods=40, freq='D')
    prices = np.random.uniform(40000, 50000, 40)
    
    sample_df = pd.DataFrame({
        'date': dates,
        'price': prices
    })
    
    analyzer = CryptoAnalyzer(short_window=7, long_window=14, rsi_period=14)
    analyzed_df, signal = analyzer.analyze(sample_df)
    
    print("Latest Signal:")
    print(signal)
    print("\nLast 5 records:")
    print(analyzed_df[['date', 'price', 'MA_short', 'MA_long', 'RSI', 'signal']].tail())
