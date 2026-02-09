"""
Trade History Module
Tracks and stores detected positions for historical viewing.
"""

import json
import os
from datetime import datetime
from typing import List, Dict


class TradeHistory:
    """Manages trade history storage and retrieval."""
    
    def __init__(self, history_file: str = "trade_history.json"):
        """
        Initialize trade history.
        
        Args:
            history_file: Path to JSON file for storing history
        """
        self.history_file = history_file
        self.trades = []
        self.load_history()
    
    def load_history(self):
        """Load trade history from file."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    self.trades = json.load(f)
                print(f"[TradeHistory] Loaded {len(self.trades)} historical trades")
            except Exception as e:
                print(f"[TradeHistory] Error loading history: {e}")
                self.trades = []
        else:
            self.trades = []
    
    def save_history(self):
        """Save trade history to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.trades, f, indent=2)
        except Exception as e:
            print(f"[TradeHistory] Error saving history: {e}")
    
    def add_trade(self, wallet: str, trader_name: str, position: Dict, market_title: str = None):
        """
        Add a new trade to history.
        
        Args:
            wallet: Trader wallet address
            trader_name: Trader's name
            position: Position data
            market_title: Human-readable market title
        """
        trade = {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "trader_wallet": wallet,
            "trader_name": trader_name,
            "market_id": position.get("market") or position.get("marketId") or position.get("conditionId"),
            "market_title": market_title or "Unknown Market",
            "outcome": position.get("outcome") or position.get("outcomeId"),
            "size": position.get("size") or position.get("shares"),
            "price": position.get("price"),
        }
        
        self.trades.append(trade)
        self.save_history()
        print(f"[TradeHistory] Added trade: {trader_name} - {market_title}")
    
    def get_recent_trades(self, limit: int = 10) -> List[Dict]:
        """
        Get most recent trades.
        
        Args:
            limit: Maximum number of trades to return
            
        Returns:
            List of recent trades
        """
        return self.trades[-limit:][::-1]  # Reverse to show newest first
    
    def get_trades_by_trader(self, trader_name: str, limit: int = 10) -> List[Dict]:
        """
        Get trades by specific trader.
        
        Args:
            trader_name: Name of trader
            limit: Maximum number of trades
            
        Returns:
            List of trades by trader
        """
        trader_trades = [t for t in self.trades if t["trader_name"] == trader_name]
        return trader_trades[-limit:][::-1]
    
    def get_trades_by_date(self, date: str) -> List[Dict]:
        """
        Get trades from specific date.
        
        Args:
            date: Date in YYYY-MM-DD format
            
        Returns:
            List of trades from that date
        """
        return [t for t in self.trades if t["date"] == date]
    
    def get_statistics(self) -> Dict:
        """
        Get trade statistics.
        
        Returns:
            Dictionary with statistics
        """
        if not self.trades:
            return {
                "total_trades": 0,
                "traders": [],
                "first_trade": None,
                "last_trade": None
            }
        
        traders = {}
        for trade in self.trades:
            name = trade["trader_name"]
            if name not in traders:
                traders[name] = 0
            traders[name] += 1
        
        return {
            "total_trades": len(self.trades),
            "traders": traders,
            "first_trade": self.trades[0]["timestamp"],
            "last_trade": self.trades[-1]["timestamp"],
            "today_trades": len(self.get_trades_by_date(datetime.now().strftime("%Y-%m-%d")))
        }
