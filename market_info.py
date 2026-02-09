"""
Market Info Module
Fetches market metadata from Polymarket Gamma API.
"""

import requests
from typing import Dict, Optional


class MarketInfo:
    """Fetches market information from Polymarket."""
    
    GAMMA_API_BASE = "https://gamma-api.polymarket.com"
    
    def __init__(self):
        """Initialize market info fetcher."""
        self.cache = {}
    
    def get_market_details(self, market_id: str) -> Optional[Dict]:
        """
        Get market details from Gamma API.
        
        Args:
            market_id: Market condition ID
            
        Returns:
            Market details dictionary or None
        """
        # Check cache
        if market_id in self.cache:
            return self.cache[market_id]
        
        try:
            # Try to fetch from markets endpoint
            url = f"{self.GAMMA_API_BASE}/markets/{market_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.cache[market_id] = data
                return data
            
            # If not found, try events endpoint
            url = f"{self.GAMMA_API_BASE}/events"
            response = requests.get(url, params={"id": market_id}, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    self.cache[market_id] = data[0] if isinstance(data, list) else data
                    return self.cache[market_id]
            
            return None
            
        except Exception as e:
            print(f"[MarketInfo] Error fetching market {market_id}: {e}")
            return None
    
    def get_market_title(self, market_id: str) -> str:
        """
        Get human-readable market title.
        
        Args:
            market_id: Market condition ID
            
        Returns:
            Market title or shortened ID if not found
        """
        details = self.get_market_details(market_id)
        
        if details:
            # Try different possible field names
            title = (details.get("question") or 
                    details.get("title") or 
                    details.get("description") or
                    details.get("market"))
            
            if title:
                return title
        
        # Fallback to shortened ID
        return f"{market_id[:8]}...{market_id[-6:]}"
    
    def get_market_url(self, market_id: str) -> str:
        """
        Get Polymarket URL for a market.
        
        Args:
            market_id: Market condition ID
            
        Returns:
            Polymarket URL
        """
        details = self.get_market_details(market_id)
        
        if details and details.get("slug"):
            return f"https://polymarket.com/event/{details['slug']}"
        
        # Fallback URL
        return f"https://polymarket.com/markets"


def main():
    """Test market info fetcher."""
    market = MarketInfo()
    
    # Test with a sample market ID (this may not exist)
    test_id = "0x1234567890abcdef"
    
    print(f"Testing market info for: {test_id}")
    title = market.get_market_title(test_id)
    url = market.get_market_url(test_id)
    
    print(f"Title: {title}")
    print(f"URL: {url}")


if __name__ == "__main__":
    main()
