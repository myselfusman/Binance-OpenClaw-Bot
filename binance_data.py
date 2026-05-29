import requests
import pandas as pd
import datetime

BINANCE_API_URL = "https://api.binance.us/api/v3"

def get_klines(symbol, interval, limit=100):
    """
    Fetch historical klines (candlestick data) from Binance Demo API.
    """
    url = f"{BINANCE_API_URL}/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        df = pd.DataFrame(data, columns=[
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "quote_asset_volume", "number_of_trades",
            "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume", "ignore"
        ])

        # Convert types
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float)

        return df
    else:
        print(f"Error fetching data for {symbol}: {response.status_code} - {response.text}")
        return None

def calculate_indicators(df):
    """
    Calculate 7-period and 30-period Simple Moving Averages.
    """
    df['SMA_7'] = df['close'].rolling(window=7).mean()
    df['SMA_30'] = df['close'].rolling(window=30).mean()

    # Calculate RSI (14 period) as an additional indicator
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI_14'] = 100 - (100 / (1 + rs))

    return df

if __name__ == "__main__":
    df = get_klines("BTCUSDT", "1h")
    if df is not None:
        df = calculate_indicators(df)
        print(df.tail())
