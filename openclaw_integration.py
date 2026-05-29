import requests
import json

def get_trading_decision(openclaw_url, coin_pair, current_price, sma_7, sma_30, rsi_14, btc_trend="Neutral"):
    """
    Sends market data to OpenClaw AI to get a trading decision.
    Falls back to simple Moving Average crossover logic if OpenClaw is unreachable.
    """
    prompt = f"""
    You are an expert AI trading bot. Analyze the following market data and decide whether to BUY, SELL, or HOLD.
    Respond ONLY with one of the three words: BUY, SELL, or HOLD.

    Coin: {coin_pair}
    Current Price: {current_price}
    7-Period SMA: {sma_7}
    30-Period SMA: {sma_30}
    RSI (14): {rsi_14}
    Bitcoin Market Trend: {btc_trend}

    Strategy guidance:
    - BUY if short-term SMA > long-term SMA (Golden Cross) and RSI is not overbought (>70).
    - SELL if short-term SMA < long-term SMA (Death Cross) or RSI is overbought.
    - Factor in the general Bitcoin trend.
    """

    payload = {
        "model": "openclaw",  # Generic placeholder, adjust if your server requires a specific model name
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1
    }

    try:
        response = requests.post(openclaw_url, json=payload, timeout=5)
        if response.status_code == 200:
            data = response.json()
            # Try to extract content from typical OpenAI/Ollama style responses
            if "choices" in data and len(data["choices"]) > 0:
                decision = data["choices"][0]["message"]["content"].strip().upper()
            elif "message" in data:
                decision = data["message"]["content"].strip().upper()
            else:
                decision = "HOLD"

            # Sanitize the response just in case the LLM was chatty
            if "BUY" in decision: return "BUY"
            if "SELL" in decision: return "SELL"
            return "HOLD"
    except Exception as e:
        print(f"OpenClaw API unavailable: {e}. Falling back to bot logic.")

    # Fallback to local Bot Logic if API fails
    if sma_7 > sma_30 and rsi_14 < 70:
        return "BUY"
    elif sma_7 < sma_30 or rsi_14 > 70:
        return "SELL"

    return "HOLD"

if __name__ == "__main__":
    # Test Fallback Logic (Invalid URL)
    decision = get_trading_decision(
        openclaw_url="http://localhost:9999/api/chat",
        coin_pair="BTCUSDT",
        current_price=50000,
        sma_7=51000,
        sma_30=49000,
        rsi_14=40
    )
    print(f"Decision: {decision}")
