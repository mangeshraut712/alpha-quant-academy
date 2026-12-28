<p align="center">
  <img src="assets/images/logo.svg" alt="Alpha Quant Academy" width="120">
</p>

<h1 align="center">Alpha Quant Academy</h1>

<p align="center">
  <strong>Institutional-Grade Quantitative Training & Multi-Model AI Stock Analysis Platform</strong>
</p>

<p align="center">
  <a href="https://mangeshraut712.github.io/alpha-quant-academy/"><strong>Live site</strong></a> •
  <a href="#-intelligent-ai-analyst-v20">AI Analyst</a> •
  <a href="#-curriculum">Curriculum</a> •
  <a href="projects/">Projects</a> •
  <a href="#-web-application">Interactive UI</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/AI--Engine-v2.0-violet?style=for-the-badge&logo=openai" alt="AI Engine">
  <img src="https://img.shields.io/badge/Backtest-Monte%20Carlo-emerald?style=for-the-badge" alt="Backtesting">
  <img src="https://img.shields.io/badge/Frontend-React%20%2B%20Vite-blue?style=for-the-badge&logo=react" alt="Frontend">
  <img src="https://img.shields.io/badge/Curriculum-7%20Tracks-orange?style=for-the-badge" alt="Curriculum">
</p>

<p align="center">
  <a href="https://mybinder.org/v2/gh/mangeshraut712/alpha-quant-academy/main?urlpath=lab">
    <img src="https://img.shields.io/badge/Launch-JupyterLab-F37626?style=for-the-badge&logo=jupyter" alt="Launch Binder">
  </a>
</p>

---

Begin with one price series. Change the observation window and check how it affects the result before comparing strategies.

[Course modules](curriculum) · [Practice problems](exercises) · [Web application](webapp)

## Screenshots

Framed captures of the live app (current UI).

<div align="center">

<img src="docs/screenshots/01-home.webp" alt="Learn quant from zero — Alpha Quant Academy home" width="720" />

<img src="docs/screenshots/02-curriculum.webp" alt="Follow a clear path — curriculum progress tracks" width="720" />

<img src="docs/screenshots/03-projects.webp" alt="Build real finance apps — projects and datasets" width="720" />

<img src="docs/screenshots/04-analyst.webp" alt="Train before you trade — AI Analyst workspace" width="720" />

</div>

---

## 🎯 Overview

**Alpha Quant Academy** is a free, comprehensive learning platform designed to take you from Python beginner to finance professional. Whether you're a business analyst, trader, data scientist, or developer, this curriculum provides hands-on, practical training with real-world financial applications.

### What Makes This Different?

| Feature | Traditional Courses | Alpha Quant Academy |
|---------|---------------------|------------------------|
| **Real-World Data** | Toy datasets | Live market data, real financial datasets |
| **Interactive Learning** | Static notebooks | Exercises with solutions, quizzes, projects |
| **Modern Stack** | Basic libraries | ML, Dashboards, APIs, Cloud deployment |
| **Career Focus** | Generic examples | Interview prep, portfolio projects |
| **Community** | Paid support | Open-source, community-driven |

---

## 🚀 Quick Start

### Option 1: Cloud (No Installation)
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/mangeshraut712/alpha-quant-academy/main?urlpath=lab)

Open this repository in JupyterLab with Binder. The first launch builds the environment from [binder/requirements.txt](binder/requirements.txt). Download your changes before closing the temporary session.

The Binder environment includes the imports for Market Data APIs, ML Fundamentals, Time Series Forecasting and Flight Data Analysis. To check the setup without fetching market data, run this in a notebook cell.

```python
import missingno
import yfinance
from sklearn.ensemble import RandomForestClassifier
from statsmodels.tsa.arima.model import ARIMA
```

### Option 2: Local Installation

```bash
# Clone the repository
git clone https://github.com/mangeshraut712/alpha-quant-academy.git
cd alpha-quant-academy

# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Launch JupyterLab
jupyter lab
```

### Option 3: Local container

From the repository root, start JupyterLab with the Binder dependencies. This mounts the checkout read/write so saved notebooks stay on your machine.

```bash
docker run --rm -it -p 127.0.0.1:8888:8888 \
  -v "$PWD:/work" -w /work python:3.12-slim \
  sh -ec 'python -m pip install -r binder/requirements.txt && exec jupyter lab --allow-root --ip=0.0.0.0 --no-browser'
```

Open the localhost URL printed by JupyterLab. Keep the access token private.

---

## 📚 Curriculum

Open a linked notebook to start learning. Unlinked modules are not yet published; see the [curriculum roadmap](curriculum/README.md) for their status.

### 🟢 Track 1: Python Fundamentals
*Perfect for beginners with no prior programming experience*

| Module | Topics | Duration |
|--------|--------|----------|
| [1.1 Python Basics](curriculum/01-fundamentals/01-python-basics/01_python_basics.ipynb) | Variables, data types, operators, I/O | 2 hours |
| [1.2 Data Structures](curriculum/01-fundamentals/02-data-structures/01_data_structures.ipynb) | Lists, dictionaries, tuples, sets | 3 hours |
| 1.3 Control Flow *(not yet published)* | Conditionals, loops, comprehensions | 2 hours |
| 1.4 Functions & Classes *(not yet published)* | Functions, OOP, decorators | 4 hours |
| 1.5 Best Practices *(not yet published)* | PEP 8, Git, testing, documentation | 3 hours |

### 🟡 Track 2: Data Analysis & Manipulation
*Master the essential data science toolkit*

| Module | Topics | Duration |
|--------|--------|----------|
| [2.1 NumPy Essentials](curriculum/02-data-analysis/01-numpy-essentials/01_numpy_essentials.ipynb) | Arrays, vectorization, linear algebra | 3 hours |
| [2.2 Pandas Mastery](curriculum/02-data-analysis/02-pandas-mastery/01_pandas_mastery.ipynb) | DataFrames, groupby, merging, pivoting | 5 hours |
| 2.3 Data Cleaning *(not yet published)* | Missing data, outliers, validation | 3 hours |
| 2.4 Exploratory Analysis *(not yet published)* | Statistics, correlations, insights | 3 hours |

### 🟠 Track 3: Data Visualization
*Create stunning, informative visualizations*

| Module | Topics | Duration |
|--------|--------|----------|
| 3.1 Matplotlib Fundamentals *(not yet published)* | Plots, styling, subplots | 3 hours |
| 3.2 Plotly Interactive *(not yet published)* | Interactive charts, animations | 3 hours |
| [3.3 Financial Charts](curriculum/03-visualization/03-financial-charts/01_financial_charts.ipynb) | Candlesticks, technical indicators | 4 hours |
| 3.4 Dashboards with Streamlit *(not yet published)* | Building web dashboards | 4 hours |

### 🔴 Track 4: Financial Analysis
*Core quantitative finance skills*

| Module | Topics | Duration |
|--------|--------|----------|
| [4.1 Market Data APIs](curriculum/04-financial-analysis/01-market-data-apis/01_market_data_apis.ipynb) | Yahoo Finance, Alpha Vantage, Bloomberg | 3 hours |
| [4.2 Options Pricing](curriculum/04-financial-analysis/02-options-pricing/01_options_pricing.ipynb) | Black-Scholes, Greeks, straddles | 5 hours |
| [4.3 Portfolio Optimization](curriculum/04-financial-analysis/03-portfolio-optimization/01_portfolio_optimization.ipynb) | MPT, Sharpe ratio, efficient frontier | 5 hours |
| [4.4 Risk Metrics](curriculum/04-financial-analysis/04-risk-metrics/01_risk_metrics.ipynb) | VaR, CVaR, stress testing | 4 hours |
| 4.5 Financial Ratios *(not yet published)* | Altman Z, DuPont, liquidity ratios | 3 hours |

### 🟣 Track 5: Machine Learning for Finance
*Apply AI to financial problems*

| Module | Topics | Duration |
|--------|--------|----------|
| [5.1 ML Fundamentals](curriculum/05-machine-learning/01-ml-fundamentals/01_ml_fundamentals.ipynb) | Scikit-learn, regression, classification | 5 hours |
| [5.2 Time Series Forecasting](curriculum/05-machine-learning/02-time-series-forecasting/01_time_series.ipynb) | ARIMA, Prophet, LSTM | 6 hours |
| 5.3 Sentiment Analysis *(not yet published)* | NLP, news analysis, social media | 4 hours |
| [5.4 Algorithmic Trading](curriculum/05-machine-learning/04-algorithmic-trading/01_algorithmic_trading.ipynb) | Strategy development, backtesting | 8 hours |

### 🛡️ Track 7: Career & Quant Strategy
*Advanced path from system design to interview readiness*

| Module | Topics | Duration |
|--------|--------|----------|
| [7.1 Alpha Arena Lab](projects/advanced/ai_stock_analyst/demo.ipynb) | Multi-agent optimization & simulation | 12 hours |
| [7.2 Advanced Components](projects/advanced/ai_stock_analyst/advanced_features.py) | Risk engineering & smart SL/TP | 4 hours |
| 7.3 Quant Interview Prep *(not yet published)* | Math, coding & market theory | 10 hours |

---

## 🤖 Intelligent AI Analyst (v2.0)

Our flagship project has been upgraded to a **Multi-Model Consensus Engine** inspired by institutional platforms like nof1.ai Alpha Arena.

### Key Capabilities:
- **Consensus Voting**: Aggregates signals from Technical, Fundamental, and Sentiment AI models.
- **Monte Carlo Backtester**: Runs 100+ simulated iterations to verify strategy robustness.
- **Drawdown Shield**: Institutional-grade risk management that pauses trading at 10% drawdown.
- **ATR Volatility Engine**: Dynamic position sizing based on real-time market noise.

```bash
# Start the AI analyst engine
python3 projects/advanced/ai_stock_analyst/enhanced_engine.py
```

---

## ✨ Features

### 📓 Interactive Notebooks
Every module includes Jupyter notebooks with:
- Clear explanations with code examples
- Hands-on exercises with solutions
- Real-world case studies
- Knowledge check quizzes

### 🎯 Practical Projects

| Level | Project | Skills Applied |
|-------|---------|----------------|
| 🟢 Beginner | [Stock Portfolio Tracker](projects/beginner/stock_portfolio_tracker/) | Pandas, Matplotlib, Numpy |
| 🟡 Intermediate | [Financial Dashboard](projects/intermediate/financial_dashboard/) | Streamlit, Plotly, APIs |
| 🔴 Advanced | [AI Stock Analyst v2.0](projects/advanced/ai_stock_analyst/) | Quant AI, Multi-agent, Risk |

### 🌐 Web Application

The Alpha Quant Academy features a modern, premium web interface built with **React**, **Tailwind CSS**, and **Framer Motion**, following **Apple** and **Japanese** design philosophies.

### Features
- **Minimalist Aesthetic**: Focus on "Ma" (negative space) and clarity.
- **Glassmorphism**: Apple-style translucent navigation and cards.
- **Smooth Animations**: Framer Motion staggered transitions.
- **Responsive**: Fully optimized for mobile and desktop.
- **Shadcn UI**: Accessible and modern component architecture.

### Viewing the Site

**Production (GitHub Pages, free):** [https://mangeshraut712.github.io/alpha-quant-academy/](https://mangeshraut712.github.io/alpha-quant-academy/)

The public UI is the Vite + React app in `webapp/`. GitHub Actions builds it with `cd webapp && npm ci && npm run build` (output `webapp/dist`) and publishes that folder to Pages. Curriculum notebooks stay in this repo; they are not part of the static site.

Local development:

```bash
cd webapp
npm install
npm run dev
```

Production-like preview (project-page base path):

```bash
cd webapp
VITE_BASE_PATH=/alpha-quant-academy/ npm run build
VITE_BASE_PATH=/alpha-quant-academy/ npm run preview
```

### Design Philosophy
- **Zen Simplicity**: Removing noise to focus on learning.
- **Precision**: Pixel-perfect alignment and typography.
- **Movement**: Sublte micro-animations to guide the eye.

### 📊 Real Financial Data
We use real-world data including:
- Historical stock prices (Yahoo Finance)
- Options chains and Greeks
- Economic indicators
- News sentiment data
- Cryptocurrency prices

---

## 🛠 Technology Stack

| Category | Technologies |
|----------|-------------|
| **Core** | Python 3.10+, Jupyter, NumPy, Pandas |
| **Visualization** | Matplotlib, Plotly, Altair, mplfinance |
| **Machine Learning** | Scikit-learn, TensorFlow, XGBoost |
| **Finance** | yfinance, QuantLib, Zipline, Backtrader |
| **Web** | Streamlit, FastAPI, Flask |
| **Database** | SQLAlchemy, PostgreSQL, Redis |
| **Cloud** | Docker, GitHub Actions, GitHub Pages |

---

## 📁 Repository Structure

```
alpha-quant-academy/
├── 📁 curriculum/              # Learning modules (01-05)
├── 📁 projects/                # Hands-on projects
│   ├── beginner/               # Stock Tracker
│   ├── intermediate/           # Financial Dashboard
│   └── advanced/               # AI Stock Analyst v2.0
├── 📁 exercises/               # Practice problems
├── 📁 data/                    # Sample datasets (CSV)
├── 📁 webapp/                  # React + Vite Interactive UI
├── 📁 assets/                  # Logos & visuals
├── 📁 docs/                    # Status reports & summaries
├── requirements.txt            # Python dependencies
└── README.md                   # You are here
```

---

## 📖 Legacy Content

This repository builds upon the excellent foundation from [JPMorgan Chase Python Training](https://github.com/jpmorganchase/python-training). The original notebooks are preserved in the `/notebooks` directory:

| Original Notebook | Enhanced Version |
|-------------------|------------------|
| `0_best_practices.ipynb` | `curriculum/01-fundamentals/05-best-practices/` |
| `1_basic.ipynb` | `curriculum/01-fundamentals/01-python-basics/` |
| `2_straddle.ipynb` | `curriculum/04-financial-analysis/02-options-pricing/` |
| `3_flights.ipynb` | `curriculum/02-data-analysis/04-exploratory-analysis/` |
| `4_webapi.ipynb` | `curriculum/04-financial-analysis/01-market-data-apis/` |
| `5_website.ipynb` | `curriculum/06-advanced-topics/01-async-programming/` |
| `6_financial_data.ipynb` | `curriculum/04-financial-analysis/01-market-data-apis/` |
| `7_advanced_plotting.ipynb` | `curriculum/03-visualization/03-financial-charts/` |
| `8_altman_z_double_prime.ipynb` | `curriculum/04-financial-analysis/05-financial-ratios/` |
| `9_3d_plotting.ipynb` | `curriculum/03-visualization/02-plotly-interactive/` |

---

## 🤝 Contributing

We welcome contributions from the community! Here's how you can help:

### Ways to Contribute
- 📝 Fix typos or improve documentation
- 🐛 Report bugs or issues
- 💡 Suggest new topics or improvements
- 📓 Submit new notebooks or exercises
- 🌍 Help with translations

### Contribution Process
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## 📄 License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **JPMorgan Chase**: For the foundational Python training resources.
- **nof1.ai Alpha Arena**: For the inspiration behind our multi-model consensus and backtesting architecture.
- **Framer Motion & Lucide**: For the premium UI components.

---

<p align="center">
  <strong>⭐ Star this repository if you find it helpful!</strong>
</p>

<p align="center">
  Made with ❤️ by the Alpha Quant Community
</p>

---

<!-- codex:project-diagram:start -->

## Project Diagram

```mermaid
flowchart LR
    A["Browser"] --> B["Vite React UI"]
    B --> C["GitHub Pages"]
    C --> D["github.io/alpha-quant-academy"]
```

_High-level flow of the deployed web experience and supporting services._

<!-- codex:project-diagram:end -->

[Repository guide](REPOSITORY_GUIDE.md) · [Contributing](CONTRIBUTING.md) · [Agent instructions](AGENTS.md)
