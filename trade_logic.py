def execute_trade(coin_dict, decision, current_price, trading_fee_pct, trade_history_list):
    """
    Executes a demo trade based on the AI/Bot decision.
    Modifies the coin_dict in-place and appends to trade_history_list.
    """
    if decision == "BUY" and coin_dict["balance"] > 0:
        # We use a fractional sizing strategy to "play safe": Use 20% of available cash
        investment_amount = coin_dict["balance"] * 0.20

        # Apply fee
        fee_amount = investment_amount * (trading_fee_pct / 100)
        net_investment = investment_amount - fee_amount

        # Calculate how much crypto we get
        crypto_bought = net_investment / current_price

        # Update balances
        coin_dict["balance"] -= investment_amount
        coin_dict["holding"] += crypto_bought

        trade_history_list.append({
            "pair": coin_dict["pair"],
            "action": "BUY",
            "price": current_price,
            "amount": crypto_bought,
            "fee": fee_amount,
            "total_value": investment_amount
        })
        return True

    elif decision == "SELL" and coin_dict["holding"] > 0:
        # Sell 100% of holding for safety
        gross_value = coin_dict["holding"] * current_price

        # Apply fee
        fee_amount = gross_value * (trading_fee_pct / 100)
        net_return = gross_value - fee_amount

        # Update balances
        crypto_sold = coin_dict["holding"]
        coin_dict["holding"] = 0.0
        coin_dict["balance"] += net_return

        trade_history_list.append({
            "pair": coin_dict["pair"],
            "action": "SELL",
            "price": current_price,
            "amount": crypto_sold,
            "fee": fee_amount,
            "total_value": gross_value
        })
        return True

    return False

def calculate_portfolio_value(coins, current_prices):
    """
    Calculates the total value (cash + crypto holdings) of the portfolio.
    """
    total_value = 0.0
    for coin in coins:
        price = current_prices.get(coin['pair'], 0.0)
        coin_value = coin['balance'] + (coin['holding'] * price)
        total_value += coin_value
    return total_value
