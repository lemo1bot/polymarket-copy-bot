"""
Position Monitor Module
Monitors trader positions in real-time using Polymarket Data API.
"""

import requests
import time
from typing import List, Dict, Set
from datetime import datetime


class PositionMonitor:
    """Monitors positions for a list of trader wallet addresses."""
    
    DATA_API_BASE = "https://data-api.polymarket.com"
    
    def __init__(self, trader_wallets: List[str], poll_interval: int = 30):
        """
        Initialize position monitor.
        
        Args:
            trader_wallets: List of wallet addresses to monitor
            poll_interval: How often to check for new positions (seconds)
        """
        self.trader_wallets = trader_wallets
        self.poll_interval = poll_interval
        self.known_positions: Dict[str, Set[str]] = {wallet: set() for wallet in trader_wallets}
        self.running = False
    
    def get_user_positions(self, wallet: str) -> List[Dict]:
        """
        Fetch current positions for a user.
        
        Args:
            wallet: Wallet address
            
        Returns:
            List of position dictionaries
        """
        try:
            url = f"{self.DATA_API_BASE}/positions"
            params = {"user": wallet}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            positions = response.json()
            return positions if isinstance(positions, list) else []
            
        except requests.exceptions.RequestException as e:
            print(f"[PositionMonitor] Error fetching positions for {wallet}: {e}")
            return []
    
    def detect_new_positions(self, wallet: str) -> List[Dict]:
        """
        Detect new positions for a wallet since last check.
        
        Args:
            wallet: Wallet address
            
        Returns:
            List of new position dictionaries
        """
        current_positions = self.get_user_positions(wallet)
        
        # Create position IDs (using market + outcome as unique identifier)
        current_position_ids = set()
        position_map = {}
        
        for pos in current_positions:
            # Handle different API response formats
            market_id = pos.get("market") or pos.get("marketId") or pos.get("conditionId", "unknown")
            outcome = pos.get("outcome") or pos.get("outcomeId", "unknown")
            position_id = f"{market_id}_{outcome}"
            
            current_position_ids.add(position_id)
            position_map[position_id] = pos
        
        # Find new positions
        new_position_ids = current_position_ids - self.known_positions[wallet]
        new_positions = [position_map[pid] for pid in new_position_ids]
        
        # Update known positions
        self.known_positions[wallet] = current_position_ids
        
        return new_positions
    
    def initialize_positions(self):
        """Initialize known positions for all traders (to avoid false positives on first run)."""
        print("[PositionMonitor] Initializing current positions for all traders...")
        
        for wallet in self.trader_wallets:
            positions = self.get_user_positions(wallet)
            position_ids = set()
            
            for pos in positions:
                market_id = pos.get("market") or pos.get("marketId") or pos.get("conditionId", "unknown")
                outcome = pos.get("outcome") or pos.get("outcomeId", "unknown")
                position_id = f"{market_id}_{outcome}"
                position_ids.add(position_id)
            
            self.known_positions[wallet] = position_ids
            print(f"  - {wallet}: {len(position_ids)} existing positions")
        
        print("[PositionMonitor] Initialization complete\n")
    
    def start_monitoring(self, callback=None):
        """
        Start monitoring positions.
        
        Args:
            callback: Function to call when new positions are detected.
                     Signature: callback(wallet, new_positions)
        """
        self.running = True
        self.initialize_positions()
        
        print(f"[PositionMonitor] Starting position monitoring (poll interval: {self.poll_interval}s)")
        print(f"[PositionMonitor] Monitoring {len(self.trader_wallets)} traders\n")
        
        try:
            while self.running:
                for wallet in self.trader_wallets:
                    new_positions = self.detect_new_positions(wallet)
                    
                    if new_positions:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        print(f"\n🔔 [{timestamp}] NEW POSITION DETECTED!")
                        print(f"   Wallet: {wallet}")
                        print(f"   New positions: {len(new_positions)}")
                        
                        for pos in new_positions:
                            market_id = pos.get("market") or pos.get("marketId") or pos.get("conditionId", "N/A")
                            outcome = pos.get("outcome") or pos.get("outcomeId", "N/A")
                            size = pos.get("size") or pos.get("shares", "N/A")
                            
                            print(f"   - Market: {market_id}")
                            print(f"     Outcome: {outcome}")
                            print(f"     Size: {size}")
                        
                        # Call callback if provided
                        if callback:
                            callback(wallet, new_positions)
                
                # Wait before next poll
                time.sleep(self.poll_interval)
                
        except KeyboardInterrupt:
            print("\n[PositionMonitor] Monitoring stopped by user")
            self.running = False
    
    def stop_monitoring(self):
        """Stop monitoring."""
        self.running = False


def main():
    """Test position monitoring."""
    # Test with a known trader
    test_wallets = [
        "0x78b9ac44a6d7d7a076c14e0ad518b301b63c6b76",  # Len9311238
    ]
    
    monitor = PositionMonitor(test_wallets, poll_interval=30)
    
    def on_new_position(wallet, positions):
        print(f"\n✅ Callback triggered for {wallet}")
        print(f"   Would copy {len(positions)} position(s)")
    
    monitor.start_monitoring(callback=on_new_position)


if __name__ == "__main__":
    main()
