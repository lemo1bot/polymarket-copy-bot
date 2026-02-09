"""
Telegram Notifier Module
Sends notifications to Telegram when top traders make new positions.
Supports interactive commands for viewing trade history.
"""

import requests
import os
from typing import Dict, List
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class TelegramNotifier:
    """Sends Telegram notifications for new trader positions."""
    
    def __init__(self, bot_token: str = None, chat_id: str = None):
        """
        Initialize Telegram notifier.
        
        Args:
            bot_token: Telegram bot token from @BotFather
            chat_id: Your Telegram chat ID
        """
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
        
        if not self.bot_token or not self.chat_id:
            print("[TelegramNotifier] ⚠️  Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env")
            print("[TelegramNotifier] Notifications disabled. Add credentials to enable.")
            self.enabled = False
        else:
            self.enabled = True
            print(f"[TelegramNotifier] ✅ Telegram notifications enabled")
    
    def send_message(self, message: str) -> bool:
        """
        Send a message to Telegram.
        
        Args:
            message: Message text to send
            
        Returns:
            True if successful, False otherwise
        """
        if not self.enabled:
            return False
        
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()
            return True
            
        except Exception as e:
            print(f"[TelegramNotifier] ❌ Failed to send message: {e}")
            return False
    
    def notify_new_position(self, wallet: str, trader_name: str, positions: List[Dict], market_info=None):
        """
        Send notification about new trader positions.
        
        Args:
            wallet: Trader wallet address
            trader_name: Trader's name
            positions: List of new position dictionaries
            market_info: Optional MarketInfo instance for fetching market names
        """
        if not self.enabled:
            return
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Build message
        message = f"🔔 <b>NEW TRADE ALERT!</b>\n\n"
        message += f"👤 <b>Trader:</b> {trader_name}\n"
        message += f"💯 <b>Win Rate:</b> 100%\n"
        message += f"🕐 <b>Time:</b> {timestamp}\n\n"
        
        for i, pos in enumerate(positions, 1):
            market_id = pos.get("market") or pos.get("marketId") or pos.get("conditionId", "Unknown")
            outcome = pos.get("outcome") or pos.get("outcomeId", "Unknown")
            size = pos.get("size") or pos.get("shares", "Unknown")
            
            # Get market name if market_info is provided
            if market_info:
                market_title = market_info.get_market_title(market_id)
                market_url = market_info.get_market_url(market_id)
            else:
                market_title = f"{market_id[:16]}..."
                market_url = "https://polymarket.com/markets"
            
            message += f"<b>Position #{i}:</b>\n"
            message += f"  📊 <b>Market:</b> {market_title}\n"
            message += f"  ✅ <b>Outcome:</b> {outcome}\n"
            message += f"  💰 <b>Size:</b> {size}\n"
            message += f"  🔗 <a href='{market_url}'>Open on Polymarket</a>\n\n"
        
        message += f"👛 <b>Wallet:</b> <code>{wallet[:10]}...{wallet[-8:]}</code>\n\n"
        message += "⚡ <i>Copy this trade on Polymarket now!</i>"
        
        # Send notification
        success = self.send_message(message)
        
        if success:
            print(f"[TelegramNotifier] ✅ Notification sent to Telegram")
        else:
            print(f"[TelegramNotifier] ❌ Failed to send notification")
    
    def send_startup_message(self, trader_count: int, trader_names: List[str]):
        """Send a message when bot starts monitoring."""
        if not self.enabled:
            return
        
        message = f"🤖 <b>Polymarket Bot Started</b>\n\n"
        message += f"👀 Monitoring <b>{trader_count}</b> traders with 100% win rate:\n\n"
        
        for name in trader_names:
            message += f"  • {name}\n"
        
        message += f"\n🔔 You'll be notified when they make new trades!"
        
        self.send_message(message)
    
    def test_notification(self):
        """Send a test notification."""
        message = "✅ <b>Test Notification</b>\n\n"
        message += "Your Polymarket Telegram bot is working!\n"
        message += "You'll receive alerts here when top traders make new positions."
        
        return self.send_message(message)


def main():
    """Test Telegram notifier."""
    print("Testing Telegram Notifier...\n")
    
    notifier = TelegramNotifier()
    
    if notifier.enabled:
        print("Sending test notification...")
        success = notifier.test_notification()
        
        if success:
            print("✅ Test notification sent! Check your Telegram.")
        else:
            print("❌ Failed to send test notification.")
    else:
        print("⚠️  Telegram not configured. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to .env")


if __name__ == "__main__":
    main()
