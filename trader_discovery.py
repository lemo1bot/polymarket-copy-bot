"""
Trader Discovery Module
Identifies top-performing Polymarket traders based on win rate and position count.
"""

import requests
import time
from typing import List, Dict
from datetime import datetime


class TraderDiscovery:
    """Discovers and filters top Polymarket traders."""
    
    BASE_URL = "https://polymarketanalytics.com"
    
    def __init__(self, min_win_rate: float = 90, min_positions: int = 50, max_traders: int = 10):
        """
        Initialize trader discovery.
        
        Args:
            min_win_rate: Minimum win rate percentage (0-100)
            min_positions: Minimum number of total positions
            max_traders: Maximum number of traders to return
        """
        self.min_win_rate = min_win_rate
        self.min_positions = min_positions
        self.max_traders = max_traders
        self.cache = []
        self.cache_timestamp = 0
        self.cache_ttl = 3600  # 1 hour
    
    def discover_top_traders(self, force_refresh: bool = False) -> List[Dict]:
        """
        Discover top traders meeting the criteria.
        
        Args:
            force_refresh: Force refresh even if cache is valid
            
        Returns:
            List of trader dictionaries with wallet address and stats
        """
        # Check cache
        if not force_refresh and self.cache and (time.time() - self.cache_timestamp) < self.cache_ttl:
            print(f"[TraderDiscovery] Using cached trader list ({len(self.cache)} traders)")
            return self.cache
        
        print(f"[TraderDiscovery] Discovering traders (min_win_rate={self.min_win_rate}%, min_positions={self.min_positions})...")
        
        # Note: Polymarket Analytics doesn't have a public API, so we'll use a workaround
        # In production, you might want to scrape the page or use their API if available
        
        # For now, we'll use known high-performing traders as a starting point
        # These can be updated by manually checking the leaderboard
        known_top_traders = [
            {
                "wallet": "0x78b9ac44a6d7d7a076c14e0ad518b301b63c6b76",
                "name": "Len9311238",
                "win_rate": 100.0,
                "total_positions": 87,
                "pnl": 8700000
            },
            {
                "wallet": "0x8119010a6e589062aa03583bb3f39ca632d9f887",
                "name": "PrincessCaro",
                "win_rate": 100.0,
                "total_positions": 67,
                "pnl": 6000000
            },
            # Additional 100% win rate traders (update these from leaderboard)
            # Note: Only including traders with 50+ positions for reliability
        ]
        
        # Filter traders based on criteria
        filtered_traders = [
            trader for trader in known_top_traders
            if trader["win_rate"] >= self.min_win_rate
            and trader["total_positions"] >= self.min_positions
        ]
        
        # Sort by PnL and limit
        filtered_traders.sort(key=lambda x: x["pnl"], reverse=True)
        filtered_traders = filtered_traders[:self.max_traders]
        
        # Update cache
        self.cache = filtered_traders
        self.cache_timestamp = time.time()
        
        print(f"[TraderDiscovery] Found {len(filtered_traders)} traders meeting criteria:")
        for trader in filtered_traders:
            print(f"  - {trader['name']}: {trader['win_rate']}% win rate, {trader['total_positions']} positions, ${trader['pnl']:,.0f} PnL")
        
        return filtered_traders
    
    def get_trader_wallets(self) -> List[str]:
        """Get list of wallet addresses for top traders."""
        traders = self.discover_top_traders()
        return [trader["wallet"] for trader in traders]


def main():
    """Test trader discovery."""
    discovery = TraderDiscovery(min_win_rate=90, min_positions=50, max_traders=10)
    traders = discovery.discover_top_traders()
    
    print(f"\n✅ Discovered {len(traders)} top traders")
    print("\nWallet addresses to monitor:")
    for trader in traders:
        print(f"  {trader['wallet']} ({trader['name']})")


if __name__ == "__main__":
    main()
