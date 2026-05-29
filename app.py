import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from binance_data import get_klines, calculate_indicators
from openclaw_integration import get_trading_decision
from trade_logic import execute_trade, calculate_portfolio_value

st.set_page_config(page_title="AI Trading Simulator", layout="wide")

# Sidebar Configuration
st.sidebar.title("Trading Configuration")

st.sidebar.subheader("API Keys & Endpoints")
binance_api_key = st.sidebar.text_input("Binance Demo API Key", type="password")
binance_api_secret = st.sidebar.text_input("Binance Demo API Secret", type="password")
openclaw_url = st.sidebar.text_input("OpenClaw API Endpoint", value="http://localhost:8000/api/chat")

st.sidebar.subheader("Trading Parameters")
timeframe = st.sidebar.selectbox("Timeframe", ["15m", "1h", "4h", "1d"], index=1)
trading_fee = st.sidebar.number_input("Trading Fee (%)", min_value=0.0, max_value=5.0, value=0.1, step=0.01)

st.sidebar.subheader("Add Coins")
new_coin = st.sidebar.text_input("Coin Pair (e.g., BTCUSDT)").upper()
allocation = st.sidebar.number_input("Allocation (USDT)", min_value=0.0, value=1000.0, step=100.0)

if "coins" not in st.session_state:
    st.session_state.coins = []

if st.sidebar.button("Add Coin"):
    if new_coin and new_coin not in [c['pair'] for c in st.session_state.coins]:
        st.session_state.coins.append({"pair": new_coin, "allocation": allocation, "balance": allocation, "holding": 0.0})
        st.sidebar.success(f"Added {new_coin} with {allocation} USDT allocation")
    elif new_coin:
        st.sidebar.warning(f"{new_coin} is already in the list.")

if "trade_history" not in st.session_state:
    st.session_state.trade_history = []
if "market_data_cache" not in st.session_state:
    st.session_state.market_data_cache = {}

# Main Dashboard
st.title("AI Trading Simulator Dashboard")

st.write("Configure your settings in the sidebar to get started.")

if not st.session_state.coins:
    st.info("No coins added yet. Add a coin pair from the sidebar to start trading.")
else:
    # 1. Fetch Market Data & Run Simulation
    if st.button("Run Trading Simulation", type="primary"):
        with st.spinner("Fetching data and running AI strategies..."):
            # Get BTC trend for OpenClaw context
            btc_df = get_klines("BTCUSDT", timeframe)
            btc_trend = "Neutral"
            if btc_df is not None:
                btc_df = calculate_indicators(btc_df)
                latest_btc = btc_df.iloc[-1]
                if latest_btc['SMA_7'] > latest_btc['SMA_30']: btc_trend = "Bullish"
                elif latest_btc['SMA_7'] < latest_btc['SMA_30']: btc_trend = "Bearish"

            # Process each coin
            for coin in st.session_state.coins:
                df = get_klines(coin['pair'], timeframe)
                if df is not None:
                    df = calculate_indicators(df)
                    st.session_state.market_data_cache[coin['pair']] = df

                    latest = df.iloc[-1]

                    # Ask OpenClaw AI
                    decision = get_trading_decision(
                        openclaw_url,
                        coin['pair'],
                        latest['close'],
                        latest['SMA_7'],
                        latest['SMA_30'],
                        latest['RSI_14'],
                        btc_trend
                    )

                    # Execute Trade
                    execute_trade(coin, decision, latest['close'], trading_fee, st.session_state.trade_history)

    st.markdown("---")

    # 2. Portfolio Stats
    st.subheader("Portfolio Performance")
    col1, col2, col3 = st.columns(3)

    total_allocation = sum([c['allocation'] for c in st.session_state.coins])

    current_prices = {}
    for coin in st.session_state.coins:
        if coin['pair'] in st.session_state.market_data_cache:
            current_prices[coin['pair']] = st.session_state.market_data_cache[coin['pair']].iloc[-1]['close']

    total_value = calculate_portfolio_value(st.session_state.coins, current_prices)
    total_pnl = total_value - total_allocation

    col1.metric("Total Initial Allocation", f"${total_allocation:,.2f}")
    col2.metric("Current Portfolio Value", f"${total_value:,.2f}")
    col3.metric("Total Profit / Loss", f"${total_pnl:,.2f}", delta=f"${total_pnl:,.2f}")

    # 3. Coin Breakdown & Charts
    st.subheader("Coin Analysis & Charts")

    # Create tabs for each coin to keep UI clean
    if st.session_state.coins:
        tabs = st.tabs([c['pair'] for c in st.session_state.coins])
        for i, coin in enumerate(st.session_state.coins):
            with tabs[i]:
                st.write(f"**Available Cash:** ${coin['balance']:,.2f} | **Holding:** {coin['holding']:.6f} {coin['pair'].replace('USDT', '')}")

                if coin['pair'] in st.session_state.market_data_cache:
                    df = st.session_state.market_data_cache[coin['pair']]

                    # Plotly Candlestick with MAs
                    fig = go.Figure()
                    fig.add_trace(go.Candlestick(
                        x=df['close_time'], open=df['open'], high=df['high'], low=df['low'], close=df['close'], name='Price'
                    ))
                    fig.add_trace(go.Scatter(x=df['close_time'], y=df['SMA_7'], mode='lines', name='SMA 7', line=dict(color='orange')))
                    fig.add_trace(go.Scatter(x=df['close_time'], y=df['SMA_30'], mode='lines', name='SMA 30', line=dict(color='blue')))

                    fig.update_layout(title=f"{coin['pair']} Price Chart", xaxis_title="Time", yaxis_title="Price (USDT)", height=500)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Run Trading Simulation to fetch chart data.")

    # 4. Trade History Ledger
    st.subheader("Trade Ledger")
    if st.session_state.trade_history:
        history_df = pd.DataFrame(st.session_state.trade_history)
        st.dataframe(history_df, use_container_width=True)
    else:
        st.write("No trades executed yet.")
