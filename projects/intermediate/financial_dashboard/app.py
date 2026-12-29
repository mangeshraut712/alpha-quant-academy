"""
📊 Financial Dashboard
======================
A Streamlit-based interactive financial dashboard

Run: streamlit run app.py
"""

from datetime import date
from zlib import crc32

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Page config
st.set_page_config(
    page_title="Financial Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-top: 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# Data Generation Functions
# ============================================================

def generate_stock_data(ticker: str, days: int = 252) -> pd.DataFrame:
    return _generate_stock_data(ticker, days, date.today())


@st.cache_data
def _generate_stock_data(ticker: str, days: int, end_date: date) -> pd.DataFrame:
    """Generate synthetic bars without changing NumPy's global random state."""
    rng = np.random.RandomState(crc32(ticker.encode("utf-8")))
    
    dates = pd.bdate_range(end=end_date, periods=days)
    
    # Random walk with drift
    returns = rng.normal(0.0005, 0.02, days)
    prices = 100 * np.exp(np.cumsum(returns))
    open_prices = prices * (1 + rng.normal(0, 0.005, days))
    close = prices
    # Anchor the bar on the open and the close so neither sits outside high/low.
    high = np.maximum(open_prices, close) * (1 + np.abs(rng.normal(0, 0.01, days)))
    low = np.minimum(open_prices, close) * (1 - np.abs(rng.normal(0, 0.01, days)))

    # Generate OHLCV
    df = pd.DataFrame({
        'Date': dates,
        'Open': open_prices,
        'High': high,
        'Low': low,
        'Close': close,
        'Volume': rng.randint(1000000, 10000000, days)
    })
    
    return df.set_index('Date')


def annual_statistics(history: pd.DataFrame) -> dict:
    """Use the last simulated bar as the reference date, independent of zoom."""
    end = history.index[-1]
    year = history.loc[history.index > end - pd.Timedelta(weeks=52)]
    previous = history.loc[history.index.year < end.year, 'Close'].iloc[-1]
    return {
        'high_52w': year['High'].max(),
        'low_52w': year['Low'].min(),
        'ytd_return': history['Close'].iloc[-1] / previous - 1,
    }


def calculate_metrics(df: pd.DataFrame) -> dict:
    """Calculate key financial metrics."""
    returns = df['Close'].pct_change().dropna()
    annual_return = returns.mean() * 252
    volatility = returns.std() * np.sqrt(252)
    # Zero or undefined volatility makes annual_return / volatility NaN or ±Infinity.
    if volatility > 0 and np.isfinite(annual_return):
        sharpe = annual_return / volatility
    else:
        sharpe = 0.0
    if not np.isfinite(sharpe):
        sharpe = 0.0

    return {
        'current_price': df['Close'].iloc[-1],
        'prev_close': df['Close'].iloc[-2],
        'change': df['Close'].iloc[-1] - df['Close'].iloc[-2],
        'change_pct': ((df['Close'].iloc[-1] / df['Close'].iloc[-2]) - 1) * 100,
        'annual_return': annual_return,
        'volatility': volatility,
        'sharpe': sharpe,
        'max_drawdown': ((df['Close'] / df['Close'].cummax()) - 1).min(),
    }


# ============================================================
# Sidebar
# ============================================================

st.sidebar.markdown("## 🎛️ Settings")

# Stock selection
tickers = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'META', 'TSLA', 'NVDA']
selected_ticker = st.sidebar.selectbox("Select Stock", tickers)

# Date range
st.sidebar.markdown("### 📅 Date Range")
period = st.sidebar.radio(
    "Period",
    ["1M", "3M", "6M", "1Y"],
    horizontal=True
)

period_map = {"1M": 21, "3M": 63, "6M": 126, "1Y": 252}
days = period_map[period]

# Technical indicators
st.sidebar.markdown("### 📈 Technical Indicators")
show_sma = st.sidebar.checkbox("SMA (20, 50)", value=True)
show_bb = st.sidebar.checkbox("Bollinger Bands", value=False)
show_volume = st.sidebar.checkbox("Volume", value=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### 💼 Portfolio Settings")
portfolio_value = st.sidebar.number_input(
    "Portfolio Value ($)", 
    min_value=1000, 
    max_value=10000000, 
    value=100000,
    step=10000
)

# ============================================================
# Main Content
# ============================================================

# Header
st.markdown(f'<h1 class="main-header">📊 {selected_ticker} Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Simulated prices and portfolio insights</p>', unsafe_allow_html=True)

# Include the previous year-end and enough bars to warm up the longest average.
history_days = period_map["1Y"] + 50
as_of = date.today()
history = _generate_stock_data(selected_ticker, history_days, as_of)
df = history.tail(days)
metrics = calculate_metrics(df)
metrics.update(annual_statistics(history))

# ============================================================
# Key Metrics Row
# ============================================================

st.markdown("### 📊 Key Metrics")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Current Price",
        f"${metrics['current_price']:.2f}",
        f"{metrics['change_pct']:+.2f}%"
    )

with col2:
    st.metric(
        "Annual Return",
        f"{metrics['annual_return']:.1%}",
    )

with col3:
    st.metric(
        "Volatility",
        f"{metrics['volatility']:.1%}",
    )

with col4:
    st.metric(
        "Sharpe Ratio",
        f"{metrics['sharpe']:.2f}",
    )

with col5:
    st.metric(
        "Max Drawdown",
        f"{metrics['max_drawdown']:.1%}",
    )

st.markdown("---")

# ============================================================
# Charts
# ============================================================

col_chart, col_stats = st.columns([2, 1])

with col_chart:
    st.markdown("### 📈 Price Chart")
    
    # Create candlestick chart
    fig = go.Figure()
    
    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='OHLC'
    ))
    
    # Technical indicators
    if show_sma:
        sma_20 = history['Close'].rolling(20).mean().tail(days)
        sma_50 = history['Close'].rolling(50).mean().tail(days)
        
        fig.add_trace(go.Scatter(
            x=df.index, y=sma_20,
            mode='lines', name='SMA 20',
            line={"color": 'orange', "width": 1}
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=sma_50,
            mode='lines', name='SMA 50',
            line={"color": 'purple', "width": 1}
        ))
    
    if show_bb:
        bb_mid = history['Close'].rolling(20).mean().tail(days)
        bb_std = history['Close'].rolling(20).std().tail(days)
        
        fig.add_trace(go.Scatter(
            x=df.index, y=bb_mid + 2*bb_std,
            mode='lines', name='Upper BB',
            line={"color": 'gray', "width": 1, "dash": 'dash'}
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=bb_mid - 2*bb_std,
            mode='lines', name='Lower BB',
            line={"color": 'gray', "width": 1, "dash": 'dash'},
            fill='tonexty', fillcolor='rgba(128,128,128,0.1)'
        ))
    
    fig.update_layout(
        height=400,
        xaxis_rangeslider_visible=False,
        template='plotly_white',
        legend={"orientation": 'h', "yanchor": 'bottom', "y": 1.02},
        margin={"l": 0, "r": 0, "t": 30, "b": 0}
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    if show_volume:
        # Volume chart
        colors = ['#26a69a' if df['Close'].iloc[i] >= df['Open'].iloc[i] 
                  else '#ef5350' for i in range(len(df))]
        
        fig_vol = go.Figure(go.Bar(
            x=df.index, y=df['Volume'],
            marker_color=colors,
            name='Volume'
        ))
        fig_vol.update_layout(
            height=150,
            template='plotly_white',
            margin={"l": 0, "r": 0, "t": 10, "b": 0},
            showlegend=False
        )
        st.plotly_chart(fig_vol, use_container_width=True)

with col_stats:
    st.markdown("### 📋 Statistics")
    
    stats_df = pd.DataFrame({
        'Metric': [
            '52-Week High',
            '52-Week Low',
            'Avg Volume',
            'Daily Return',
            'YTD Return',
        ],
        'Value': [
            f"${metrics['high_52w']:.2f}",
            f"${metrics['low_52w']:.2f}",
            f"{df['Volume'].mean()/1e6:.1f}M",
            f"{df['Close'].pct_change().mean():.3%}",
            f"{metrics['ytd_return']:.1%}",
        ]
    })
    
    st.dataframe(stats_df, hide_index=True, use_container_width=True)
    
    st.markdown("### 📊 Return Distribution")
    
    returns = df['Close'].pct_change().dropna() * 100
    fig_hist = px.histogram(
        returns, nbins=30,
        template='plotly_white',
        labels={'value': 'Daily Return (%)'}
    )
    fig_hist.update_layout(
        height=200,
        showlegend=False,
        margin={"l": 0, "r": 0, "t": 10, "b": 0}
    )
    st.plotly_chart(fig_hist, use_container_width=True)

# ============================================================
# Portfolio Analysis
# ============================================================

st.markdown("---")
st.markdown("### 💼 Portfolio Analysis")

col_port1, col_port2 = st.columns(2)

with col_port1:
    st.markdown("#### Allocation")
    
    # Simulated portfolio allocation
    allocation = pd.DataFrame({
        'Asset': ['Stocks', 'Bonds', 'Cash', 'Alternatives'],
        'Weight': [0.60, 0.25, 0.10, 0.05]
    })
    allocation['Value'] = allocation['Weight'] * portfolio_value
    
    fig_pie = px.pie(
        allocation, values='Weight', names='Asset', hover_data={'Value': ':$,.2f'},
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_pie.update_layout(height=300, margin={"l": 0, "r": 0, "t": 30, "b": 0})
    st.plotly_chart(fig_pie, use_container_width=True)

with col_port2:
    st.markdown("#### Performance Comparison")
    
    # Generate comparison data
    benchmark = _generate_stock_data('SPY', history_days, as_of).tail(days)
    
    stock_norm = df['Close'] / df['Close'].iloc[0] * 100
    bench_norm = benchmark['Close'] / benchmark['Close'].iloc[0] * 100
    
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatter(x=df.index, y=stock_norm, name=selected_ticker, line={"color": '#1f77b4'}))
    fig_comp.add_trace(go.Scatter(x=benchmark.index, y=bench_norm, name='S&P 500', line={"color": '#ff7f0e'}))
    
    fig_comp.update_layout(
        height=300,
        template='plotly_white',
        legend={"orientation": 'h', "yanchor": 'bottom', "y": 1.02},
        yaxis_title='Normalized (Base=100)',
        margin={"l": 0, "r": 0, "t": 30, "b": 0}
    )
    st.plotly_chart(fig_comp, use_container_width=True)

# ============================================================
# Footer
# ============================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.9rem;'>
        📊 Python Finance Academy | Financial Dashboard Demo<br>
        Data is simulated for educational purposes only
    </div>
    """,
    unsafe_allow_html=True
)
