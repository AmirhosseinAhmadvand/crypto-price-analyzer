# 🚀 Crypto God Dashboard

**Real-time Cryptocurrency Trading Dashboard with Technical Analysis**

A professional trading platform that provides real-time cryptocurrency prices, advanced technical indicators (RSI, Moving Averages), and AI-powered trading signals.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?style=for-the-badge&logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

---

## 🌟 Features

- 📊 **Real-time Prices** - Live cryptocurrency prices from CoinGecko API
- 📈 **Technical Analysis** - RSI (14), Moving Averages (7/14), Crossover Detection
- 🎯 **Trading Signals** - STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL with confidence score
- 🕯️ **Interactive Charts** - Professional line charts with Lightweight Charts
- 🌙 **Dark Theme** - Modern glassmorphism UI with neon effects
- 📱 **Responsive** - Works on desktop and mobile
- 🔄 **Auto-refresh** - Prices update every 5 seconds
- 🌍 **Bilingual** - English and Persian (Farsi) support

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| **Backend** | Python 3.10+, FastAPI |
| **Frontend** | HTML5, Tailwind CSS, JavaScript |
| **Charts** | Lightweight Charts (TradingView) |
| **Data Source** | CoinGecko API |
| **Analysis** | Pandas, NumPy |
| **Architecture** | Modular (scraper, analyzer, api) |

---

## 📊 Technical Indicators

### RSI (Relative Strength Index)
- **Period:** 14 days
- **Oversold:** RSI < 30 → Buy signal
- **Overbought:** RSI > 70 → Sell signal
- **Neutral:** 30 ≤ RSI ≤ 70

### Moving Average Crossover
- **Short MA:** 7 days
- **Long MA:** 14 days
- **Bullish Crossover:** Short MA crosses above Long MA
- **Bearish Crossover:** Short MA crosses below Long MA

### Signal Logic
| Signal | Condition |
|--------|-----------|
| 🟢🟢 STRONG_BUY | MA bullish + RSI < 30 |
| 🟢 BUY | MA bullish OR RSI < 30 |
| 🟡 HOLD | No clear signal |
| 🔴 SELL | MA bearish OR RSI > 70 |
| 🔴🔴 STRONG_SELL | MA bearish + RSI > 70 |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/AmirhosseinAhmadvand/crypto-price-analyzer.git
cd crypto-price-analyzer
