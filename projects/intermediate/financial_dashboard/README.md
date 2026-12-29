# Financial Dashboard - Intermediate Project

## 📋 Project Overview

Explore simulated prices and portfolio charts in Streamlit. Changing the chart period selects recent bars from the same generated history. Moving averages and Bollinger bands include observations before the visible window. Hover over a portfolio slice to see its dollar amount at the selected portfolio value.

The 52-week range uses daily highs and lows over the trailing 52 weeks. Year-to-date return compares the last simulated close with the final close of the previous calendar year.

## 🎯 Learning Objectives

- Create interactive web applications with Streamlit
- Build professional financial visualizations with Plotly
- Implement real-time data updates
- Design user-friendly interfaces

## 🛠 Prerequisites

- Module 2: Data Analysis (NumPy, Pandas)
- Module 3: Visualization
- Module 4.1: Market Data APIs

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install streamlit plotly pandas numpy
```

### 2. Run the Dashboard

```bash
streamlit run app.py
```

### 3. Open in Browser

Navigate to `http://localhost:8501`

## ✨ Features

- **📊 Real-time Metrics** - Current price, returns, volatility
- **📈 Interactive Charts** - Candlestick with technical indicators
- **💼 Portfolio Analysis** - Allocation and performance comparison
- **🎛️ Customizable Settings** - Period selection, indicator toggles

The period selector shows the most recent 21, 63, 126 or 252 business days from the same simulated year for each ticker and the benchmark. For a given ticker and history length, simulated prices and volume repeat across Python restarts. Each dashboard run uses the same dates for the stock and SPY, ending on the current weekday or the preceding Friday on weekends. Cached histories refresh when the local date changes.

## 🎯 Challenge Extensions

- [ ] Connect to real market data (yfinance)
- [ ] Add news sentiment analysis
- [ ] Implement portfolio optimization
- [ ] Add alert notifications
- [ ] Deploy to Streamlit Cloud

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/)
