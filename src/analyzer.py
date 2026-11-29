"""
Module for analyzing cryptocurrency price trends.
Uses Moving Average, RSI, and MACD for professional trading signals.
"""

import pandas as pd
import numpy as np
from typing import Tuple


class CryptoAnalyzer:
    """Analyzes cryptocurrency price data and generates trading signals."""
    
    def __init__(self, short_window: int = 7, long_window: int = 14, rsi_period: int = 14):
        self.short_window = short_window
        self.long_window = long_window
        self.rsi_period = rsi_period
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculates short and long-term moving averages."""
        if df.empty:
            return df
        
        df = df.copy()
        df['MA_short'] = df['price'].rolling(window=self.short_window).mean()
        df['MA_long'] = df['price'].rolling(window=self.long_window).mean()
        
        return df
    
    def calculate_rsi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculates Relative Strength Index (RSI)."""
        if df.empty or len(df) < self.rsi_period + 1:
            df = df.copy() if not df.empty else df
            if not df.empty:
                df['RSI'] = np.nan
            return df
        
        df = df.copy()
        delta = df['price'].diff()
        
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        
        avg_gain = gain.rolling(window=self.rsi_period).mean()
        avg_loss = loss.rolling(window=self.rsi_period).mean()
        
        # ✅ جلوگیری از تقسیم بر صفر
        rs = avg_gain / avg_loss.replace(0, np.nan)
        df['RSI'] = 100 - (100 / (1 + rs))
        
        return df
    
    def calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates MACD (Moving Average Convergence Divergence).
        
        MACD Line = EMA(12) - EMA(26)
        Signal Line = EMA(9) of MACD Line
        Histogram = MACD Line - Signal Line
        """
        df = df.copy() if not df.empty else df
        
        # ✅ اگر داده کم بود، با 0 پر کن (نه NaN)
        if df.empty or len(df) < 26:
            if not df.empty:
                df['MACD'] = 0.0
                df['MACD_Signal'] = 0.0
                df['MACD_Histogram'] = 0.0
            return df
        
        # Calculate EMAs
        ema_12 = df['price'].ewm(span=12, adjust=False).mean()
        ema_26 = df['price'].ewm(span=26, adjust=False).mean()
        
        # MACD Line
        df['MACD'] = ema_12 - ema_26
        
        # Signal Line (9-period EMA of MACD)
        df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        
        # Histogram
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # ✅ پر کردن NaN های اولیه با 0
        df['MACD'] = df['MACD'].fillna(0.0)
        df['MACD_Signal'] = df['MACD_Signal'].fillna(0.0)
        df['MACD_Histogram'] = df['MACD_Histogram'].fillna(0.0)
        
        return df
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals based on MA crossover + RSI + MACD.
        
        Signal Logic:
        - STRONG_BUY: All 3 bullish
        - STRONG_SELL: All 3 bearish
        - BUY: 2 out of 3 bullish
        - SELL: 2 out of 3 bearish
        - HOLD: Mixed signals
        """
        if df.empty or 'MA_short' not in df.columns:
            return df
        
        df = df.copy()
        df['signal'] = 'HOLD'
        
        # ✅ اطمینان از وجود ستون‌های MACD
        if 'MACD' not in df.columns:
            df['MACD'] = 0.0
        if 'MACD_Signal' not in df.columns:
            df['MACD_Signal'] = 0.0
        if 'MACD_Histogram' not in df.columns:
            df['MACD_Histogram'] = 0.0
        if 'RSI' not in df.columns:
            df['RSI'] = 50.0
        
        # Detect MA crossover
        df['MA_crossover'] = False
        for i in range(1, len(df)):
            try:
                ma_short_curr = df['MA_short'].iloc[i]
                ma_short_prev = df['MA_short'].iloc[i-1]
                ma_long_curr = df['MA_long'].iloc[i]
                ma_long_prev = df['MA_long'].iloc[i-1]
                
                if pd.notna(ma_short_curr) and pd.notna(ma_short_prev):
                    if ma_short_prev <= ma_long_prev and ma_short_curr > ma_long_curr:
                        df.loc[df.index[i], 'MA_crossover'] = True
                    elif ma_short_prev >= ma_long_prev and ma_short_curr < ma_long_curr:
                        df.loc[df.index[i], 'MA_crossover'] = True
            except (IndexError, KeyError):
                pass
        
        # Generate signals based on 3 indicators
        for i in range(len(df)):
            try:
                ma_short = df['MA_short'].iloc[i]
                ma_long = df['MA_long'].iloc[i]
                
                if pd.isna(ma_short) or pd.isna(ma_long):
                    df.loc[df.index[i], 'signal'] = 'HOLD'
                    continue
                
                # Indicator 1: MA
                ma_bullish = ma_short > ma_long
                
                # Indicator 2: RSI (با بررسی امن)
                rsi = 50.0
                try:
                    rsi_val = df['RSI'].iloc[i]
                    if pd.notna(rsi_val):
                        rsi = rsi_val
                except (KeyError, IndexError):
                    pass
                
                rsi_bullish = rsi < 30
                rsi_bearish = rsi > 70
                
                # Indicator 3: MACD (با بررسی امن)
                macd_bullish = False
                macd_bearish = False
                try:
                    macd_val = df['MACD'].iloc[i]
                    signal_val = df['MACD_Signal'].iloc[i]
                    if pd.notna(macd_val) and pd.notna(signal_val):
                        macd_bullish = macd_val > signal_val
                        macd_bearish = macd_val < signal_val
                except (KeyError, IndexError):
                    pass
                
                # Count signals
                bullish_count = sum([ma_bullish, rsi_bullish, macd_bullish])
                bearish_count = sum([not ma_bullish, rsi_bearish, macd_bearish])
                
                # Generate signal
                if bullish_count == 3:
                    df.loc[df.index[i], 'signal'] = 'STRONG_BUY'
                elif bearish_count == 3:
                    df.loc[df.index[i], 'signal'] = 'STRONG_SELL'
                elif bullish_count >= 2:
                    df.loc[df.index[i], 'signal'] = 'BUY'
                elif bearish_count >= 2:
                    df.loc[df.index[i], 'signal'] = 'SELL'
                else:
                    df.loc[df.index[i], 'signal'] = 'HOLD'
                    
            except (IndexError, KeyError):
                df.loc[df.index[i], 'signal'] = 'HOLD'
        
        return df
    
    def calculate_confidence(self, df: pd.DataFrame) -> int:
        """Calculates confidence level for the latest signal."""
        if df.empty or len(df) < 2:
            return 50
        
        latest = df.iloc[-1]
        confidence = 50
        
        # Factor 1: MA trend strength
        try:
            ma_short = latest.get('MA_short')
            ma_long = latest.get('MA_long')
            if pd.notna(ma_short) and pd.notna(ma_long) and ma_long != 0:
                ma_diff = abs(ma_short - ma_long) / ma_long * 100
                confidence += min(15, int(ma_diff * 2))
        except:
            pass
        
        # Factor 2: RSI extremity
        try:
            rsi = latest.get('RSI')
            if pd.notna(rsi):
                if rsi < 30 or rsi > 70:
                    confidence += 15
                elif rsi < 40 or rsi > 60:
                    confidence += 10
        except:
            pass
        
        # Factor 3: MACD strength
        try:
            histogram = latest.get('MACD_Histogram')
            if pd.notna(histogram) and abs(histogram) > 0:
                confidence += min(10, int(abs(histogram) * 100))
        except:
            pass
        
        # Factor 4: Crossover
        try:
            if latest.get('MA_crossover', False):
                confidence += 10
        except:
            pass
        
        return min(95, max(50, confidence))
    
    def get_latest_signal(self, df: pd.DataFrame) -> dict:
        """Gets the most recent trading signal with all indicators."""
        if df.empty:
            return {
                'signal': 'NO_DATA',
                'price': None,
                'date': None,
                'trend': 'UNKNOWN',
                'rsi': None,
                'macd': None,
                'macd_signal': None,
                'macd_histogram': None,
                'confidence': 50
            }
        
        latest = df.iloc[-1]
        
        # Calculate trend
        trend = 'UNKNOWN'
        try:
            if len(df) >= 7:
                price_7d_ago = df['price'].iloc[-7]
                price_now = df['price'].iloc[-1]
                if price_7d_ago != 0:
                    trend_change = (price_now - price_7d_ago) / price_7d_ago * 100
                    
                    if trend_change > 2:
                        trend = 'STRONG_UP'
                    elif trend_change > 0:
                        trend = 'UP'
                    elif trend_change > -2:
                        trend = 'DOWN'
                    else:
                        trend = 'STRONG_DOWN'
        except:
            pass
        
        confidence = self.calculate_confidence(df)
        
        # ✅ استخراج امن مقادیر
        def safe_get(col):
            try:
                val = latest.get(col)
                return val if pd.notna(val) else None
            except:
                return None
        
        return {
            'signal': latest.get('signal', 'HOLD'),
            'price': safe_get('price'),
            'date': safe_get('date'),
            'trend': trend,
            'rsi': safe_get('RSI'),
            'ma_short': safe_get('MA_short'),
            'ma_long': safe_get('MA_long'),
            'macd': safe_get('MACD'),
            'macd_signal': safe_get('MACD_Signal'),
            'macd_histogram': safe_get('MACD_Histogram'),
            'confidence': confidence
        }
    
    def analyze(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
        """Complete analysis pipeline."""
        if df.empty:
            return df, {'signal': 'NO_DATA'}
        
        # Step 1: Moving averages
        df = self.calculate_moving_averages(df)
        
        # Step 2: RSI
        df = self.calculate_rsi(df)
        
        # Step 3: MACD
        df = self.calculate_macd(df)
        
        # Step 4: Generate signals
        df = self.generate_signals(df)
        
        # Step 5: Get latest signal
        latest_signal = self.get_latest_signal(df)
        
        return df, latest_signal


# Quick test
if __name__ == "__main__":
    print("=" * 60)
    print("Testing CryptoAnalyzer with MACD")
    print("=" * 60)
    
    # Create sample data
    dates = pd.date_range(start='2026-01-01', periods=40, freq='D')
    prices = np.random.uniform(40000, 50000, 40)
    
    sample_df = pd.DataFrame({
        'date': dates,
        'price': prices
    })
    
    analyzer = CryptoAnalyzer(short_window=7, long_window=14, rsi_period=14)
    analyzed_df, signal = analyzer.analyze(sample_df)
    
    print("\nLatest Signal:")
    for key, value in signal.items():
        print(f"  {key}: {value}")
    
    print("\nLast 5 records:")
    cols = ['date', 'price', 'MA_short', 'MA_long', 'RSI', 'MACD', 'signal']
    available_cols = [c for c in cols if c in analyzed_df.columns]
    print(analyzed_df[available_cols].tail())
    
    print("\n✅ Test completed successfully!")
