# Financial Dashboard - Intermediate Project

## 📋 Project Overview

Build an interactive financial dashboard using Streamlit that provides real-time stock analysis, portfolio tracking, and data visualization.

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

The period selector shows the most recent 21, 63, 126 or 252 business days from the same simulated year for each ticker and the benchmark. Switching periods keeps the latest price unchanged within the session.

## 🎯 Challenge Extensions

- [ ] Connect to real market data (yfinance)
- [ ] Add news sentiment analysis
- [ ] Implement portfolio optimization
- [ ] Add alert notifications
- [ ] Deploy to Streamlit Cloud

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/)
