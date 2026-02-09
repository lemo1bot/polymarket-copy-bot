"""
Trade Executor Module
Executes trades on Polymarket using the CLOB API.
"""

import os
from typing import Dict, Optional
from datetime import datetime
from dotenv import load_dotenv

# Try to import CLOB client, but make it optional for monitor-only mode
try:
    from py_clob_client.client import ClobClient
    from py_clob_client.clob_types import OrderArgs, OrderType
    CLOB_AVAILABLE = True
except ImportError:
    CLOB_AVAILABLE = False
    print("[TradeExecutor] ⚠️  py-clob-client not installed. Trading disabled, monitor-only mode available.")

load_dotenv()


class TradeExecutor:
    """Executes trades on Polymarket."""
    
    def __init__(self, 
                 private_key: Optional[str] = None,
                 chain_id: int = 137,
                 dry_run: bool = True):
        """
        Initialize trade executor.
        
        Args:
            private_key: Ethereum private key for signing transactions
            chain_id: Chain ID (137 for Polygon mainnet)
            dry_run: If True, simulate trades without executing
        """
        self.dry_run = dry_run
        self.chain_id = chain_id
        self.client = None
        
        # Load private key from env if not provided
        if private_key is None:
            private_key = os.getenv("POLYMARKET_PRIVATE_KEY")
        
        # Initialize client if not in dry run and key is available
        if not dry_run and private_key:
            if not CLOB_AVAILABLE:
                print("[TradeExecutor] ⚠️  Cannot enable trading: py-clob-client not installed")
                print("[TradeExecutor] Install with: pip3 install --user py-clob-client")
                print("[TradeExecutor] Running in dry-run mode")
                self.dry_run = True
            else:
                try:
                    self.client = ClobClient(
                        key=private_key,
                        chain_id=chain_id,
                        host="https://clob.polymarket.com"
                    )
                    print("[TradeExecutor] ✅ Connected to Polymarket CLOB")
                except Exception as e:
                    print(f"[TradeExecutor] ⚠️  Failed to initialize client: {e}")
                    print("[TradeExecutor] Running in dry-run mode")
                    self.dry_run = True
        else:
            print("[TradeExecutor] Running in DRY-RUN mode (no trades will be executed)")
    
    def calculate_position_size(self, 
                                strategy: str = "fixed",
                                fixed_amount: float = 10,
                                percentage: float = 5,
                                balance: float = 100) -> float:
        """
        Calculate position size based on strategy.
        
        Args:
            strategy: "fixed", "percentage", or "proportional"
            fixed_amount: Fixed USD amount
            percentage: Percentage of balance
            balance: Current balance
            
        Returns:
            Position size in USD
        """
        if strategy == "fixed":
            return fixed_amount
        elif strategy == "percentage":
            return (percentage / 100) * balance
        else:
            return fixed_amount  # Default to fixed
    
    def execute_trade(self,
                     market_id: str,
                     outcome: str,
                     side: str,
                     size: float,
                     price: Optional[float] = None) -> Dict:
        """
        Execute a trade.
        
        Args:
            market_id: Market identifier
            outcome: Outcome to bet on
            side: "BUY" or "SELL"
            size: Position size in USD
            price: Limit price (optional, uses market price if None)
            
        Returns:
            Trade result dictionary
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        trade_info = {
            "timestamp": timestamp,
            "market_id": market_id,
            "outcome": outcome,
            "side": side,
            "size": size,
            "price": price or "MARKET",
            "status": "DRY_RUN" if self.dry_run else "EXECUTED"
        }
        
        if self.dry_run:
            print(f"\n💰 [DRY-RUN] Trade Simulation [{timestamp}]")
            print(f"   Market: {market_id}")
            print(f"   Outcome: {outcome}")
            print(f"   Side: {side}")
            print(f"   Size: ${size:.2f}")
            print(f"   Price: {price or 'MARKET'}")
            print(f"   ⚠️  No actual trade executed (dry-run mode)\n")
            
            return trade_info
        
        # Execute real trade
        try:
            if not CLOB_AVAILABLE:
                print(f"   ❌ Cannot execute trade: py-clob-client not installed\n")
                trade_info["status"] = "FAILED"
                trade_info["error"] = "py-clob-client not installed"
                return trade_info
            
            print(f"\n💰 Executing Trade [{timestamp}]")
            print(f"   Market: {market_id}")
            print(f"   Outcome: {outcome}")
            print(f"   Side: {side}")
            print(f"   Size: ${size:.2f}")
            
            # Create order
            order = OrderArgs(
                token_id=outcome,
                price=price if price else 0.5,  # Default to 0.5 if market order
                size=size,
                side=side.upper(),
                order_type=OrderType.GTC  # Good Till Cancelled
            )
            
            # Submit order
            result = self.client.create_order(order)
            
            trade_info["order_id"] = result.get("orderID")
            trade_info["status"] = "EXECUTED"
            
            print(f"   ✅ Order placed: {result.get('orderID')}\n")
            
            return trade_info
            
        except Exception as e:
            print(f"   ❌ Trade failed: {e}\n")
            trade_info["status"] = "FAILED"
            trade_info["error"] = str(e)
            return trade_info
    
    def copy_position(self,
                     position: Dict,
                     position_size: float) -> Dict:
        """
        Copy a position from another trader.
        
        Args:
            position: Position dictionary from position monitor
            position_size: Size to use for the copy trade
            
        Returns:
            Trade result
        """
        market_id = position.get("market") or position.get("marketId") or position.get("conditionId")
        outcome = position.get("outcome") or position.get("outcomeId")
        
        # Assume BUY side for copying (trader opened a position)
        return self.execute_trade(
            market_id=market_id,
            outcome=outcome,
            side="BUY",
            size=position_size
        )


def main():
    """Test trade executor."""
    executor = TradeExecutor(dry_run=True)
    
    # Simulate a trade
    test_position = {
        "market": "0x1234567890abcdef",
        "outcome": "YES",
        "size": 100
    }
    
    result = executor.copy_position(test_position, position_size=10)
    print(f"Trade result: {result}")


if __name__ == "__main__":
    main()
