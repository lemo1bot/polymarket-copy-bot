"""
Test script to add sample trades to history for demonstration.
"""

from trade_history import TradeHistory
from datetime import datetime, timedelta
import random

def add_sample_trades():
    """Add sample trades to demonstrate the bot features."""
    history = TradeHistory()
    
    # Sample markets
    markets = [
        ("Will Bitcoin reach $100k in 2026?", "YES", 500),
        ("Trump wins 2024 election?", "NO", 1000),
        ("ETH above $5000 by March?", "YES", 750),
        ("Will there be a recession in 2026?", "NO", 300),
        ("AI reaches AGI by 2027?", "YES", 200),
        ("S&P 500 above 6000 by year end?", "YES", 600),
    ]
    
    traders = [
        ("0x78b9ac44a6d7d7a076c14e0ad518b301b63c6b76", "Len9311238"),
        ("0x8119010a6e589062aa03583bb3f39ca632d9f887", "PrincessCaro")
    ]
    
    print("Adding sample trades to history...\n")
    
    # Add trades from the past few days
    for i in range(15):
        # Random time in the past 3 days
        days_ago = random.randint(0, 3)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        trade_time = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        
        # Random trader and market
        wallet, trader_name = random.choice(traders)
        market_title, outcome, size = random.choice(markets)
        
        # Create position dict
        position = {
            "market": f"0x{''.join(random.choices('0123456789abcdef', k=40))}",
            "outcome": outcome,
            "size": size,
            "price": round(random.uniform(0.4, 0.8), 2)
        }
        
        # Manually create trade entry with custom timestamp
        trade = {
            "timestamp": trade_time.isoformat(),
            "date": trade_time.strftime("%Y-%m-%d"),
            "time": trade_time.strftime("%H:%M:%S"),
            "trader_wallet": wallet,
            "trader_name": trader_name,
            "market_id": position["market"],
            "market_title": market_title,
            "outcome": outcome,
            "size": size,
            "price": position["price"],
        }
        
        history.trades.append(trade)
        print(f"✅ Added: {trader_name} - {market_title} ({outcome}) - {trade['date']} {trade['time']}")
    
    # Save to file
    history.save_history()
    print(f"\n✅ Added {len(history.trades)} sample trades to trade_history.json")
    print("\nNow try these commands in Telegram:")
    print("  /history - View recent trades")
    print("  /today - View today's trades")
    print("  /stats - View statistics")
    print("  /trader Len9311238 - View Len's trades")

if __name__ == "__main__":
    add_sample_trades()
