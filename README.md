# AI Trading Simulator Dashboard

This is an interactive cryptocurrency paper-trading simulator built with **Streamlit**. It fetches real market data from Binance, computes technical indicators, and integrates with **OpenClaw AI** (an open-source LLM agent) to make intelligent `BUY`, `SELL`, or `HOLD` decisions based on historical data.

The project uses a clean, modular multi-file architecture to ensure maintainability and easy future upgrades.

## Features
- **Interactive UI:** Built with Streamlit, providing real-time configuration for API keys, trading fees, and coins.
- **Real Market Data:** Fetches live candlestick data from the Binance API.
- **Technical Indicators:** Automatically calculates Short-term (7-day) and Long-term (30-day) Simple Moving Averages (SMA), as well as Relative Strength Index (RSI).
- **AI Integration (OpenClaw):** Sends formatted market data to your locally hosted OpenClaw API to dynamically determine the best trade.
- **Algorithmic Fallback:** If the AI is unreachable, the bot falls back to traditional "Golden Cross" / "Death Cross" logic mixed with RSI to ensure safety.
- **Safe Trading Logic:** Executes "Fractional Buys" (uses 20% of available allocated cash) and "Full Sells" (liquidates 100% of holdings) to manage risk. Includes dynamic trading fee calculation.
- **Visualizations:** Renders interactive Plotly candlestick charts with SMA overlays and provides a detailed trade ledger.

## Architecture & File Structure
- `app.py`: The main Streamlit dashboard and UI runner.
- `binance_data.py`: Handles fetching candlestick data and computing Pandas indicators.
- `openclaw_integration.py`: Handles the prompt generation and API request to the OpenClaw LLM.
- `trade_logic.py`: Contains the core logic for calculating positions, fees, and tracking simulated balances.
- `test_app.py` / `test_trade.py`: Unit test files for verifying bot functionality.
- `requirements.txt`: Project dependencies.

## Installation & Setup

1. **Clone the repository:**
   Ensure you have Python 3.8+ installed on your system.

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Dashboard:**
   ```bash
   streamlit run app.py
   ```

## Usage
1. Open the local URL provided by Streamlit (usually http://localhost:8501).
2. In the Sidebar, configure your API settings, trading fee, and desired timeframe.
3. Add a coin pair (e.g., BTCUSDT, ETHUSDT) and allocate an initial simulated USDT balance.
4. Click **Run Trading Simulation**.
5. Analyze the generated charts, AI trading decisions, and final portfolio Profit & Loss (PnL) in the main dashboard.

## Notes for Future Edits
Because the project is split into modules, if you want to:
- Change the Trading Strategy/Sizing: Edit `trade_logic.py`.
- Change the AI Prompt: Edit `openclaw_integration.py`.
- Add New Indicators (MACD, Bollinger Bands): Edit `binance_data.py`.

*(Note: There are also two small optional test files `test_app.py` and `test_trade.py` but you can omit them from your personal repo if you don't plan on running unittests locally).*