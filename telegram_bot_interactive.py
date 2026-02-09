"""
Interactive Polymarket Telegram Bot
Monitors top traders and provides interactive commands for viewing history.
"""

import argparse
import yaml
import requests
import time
import threading
from datetime import datetime
from typing import List, Dict

from trader_discovery import TraderDiscovery
from position_monitor import PositionMonitor
from telegram_notifier import TelegramNotifier
from market_info import MarketInfo
from trade_history import TradeHistory


class InteractiveTelegramBot:
    """Interactive Telegram bot with command support."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the interactive bot."""
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        print("=" * 60)
        print("📱 Interactive Polymarket Telegram Bot")
        print("=" * 60)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Initialize components
        self.trader_discovery = TraderDiscovery(
            min_win_rate=self.config['trader_selection']['min_win_rate'],
            min_positions=self.config['trader_selection']['min_positions'],
            max_traders=self.config['trader_selection']['max_traders']
        )
        
        self.telegram = TelegramNotifier()
        self.market_info = MarketInfo()
        self.history = TradeHistory()
        self.position_monitor = None
        self.trader_names = {}
        self.last_update_id = 0
        self.running = False
    
    def on_new_position(self, wallet: str, positions: List[Dict]):
        """Callback when new positions are detected."""
        trader_name = self.trader_names.get(wallet, "Unknown Trader")
        
        # Add to history and send notification
        for pos in positions:
            market_id = pos.get("market") or pos.get("marketId") or pos.get("conditionId")
            market_title = self.market_info.get_market_title(market_id) if market_id else "Unknown"
            self.history.add_trade(wallet, trader_name, pos, market_title)
        
        # Send Telegram notification
        self.telegram.notify_new_position(wallet, trader_name, positions, self.market_info)
    
    def handle_command(self, command: str, chat_id: str):
        """Handle incoming Telegram commands."""
        command = command.lower().strip()
        
        if command == "/start" or command == "/help":
            self.send_help_message()
        
        elif command == "/history" or command.startswith("/history"):
            parts = command.split()
            limit = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 10
            self.send_history(limit)
        
        elif command == "/stats":
            self.send_statistics()
        
        elif command == "/today":
            self.send_today_trades()
        
        elif command.startswith("/trader"):
            parts = command.split(maxsplit=1)
            if len(parts) > 1:
                self.send_trader_history(parts[1])
            else:
                self.telegram.send_message("Usage: /trader <trader_name>")
        
        elif command == "/status":
            self.send_status()
        
        else:
            self.telegram.send_message(f"Unknown command. Use /help to see available commands.")
    
    def send_help_message(self):
        """Send help message with available commands."""
        message = "🤖 <b>OkayTradeX Bot Commands</b>\n\n"
        message += "<b>📊 Trade History:</b>\n"
        message += "/history [N] - View last N trades (default 10)\n"
        message += "/today - View today's trades\n"
        message += "/trader <name> - View trades by specific trader\n\n"
        message += "<b>📈 Statistics:</b>\n"
        message += "/stats - View overall statistics\n"
        message += "/status - View bot status\n\n"
        message += "<b>ℹ️ Help:</b>\n"
        message += "/help - Show this message\n\n"
        message += "💡 <i>Tip: You'll get instant alerts when traders make new positions!</i>"
        
        self.telegram.send_message(message)
    
    def send_history(self, limit: int = 10):
        """Send recent trade history."""
        trades = self.history.get_recent_trades(limit)
        
        if not trades:
            self.telegram.send_message("📭 No trades detected yet. Waiting for traders to make moves...")
            return
        
        message = f"📊 <b>Last {len(trades)} Trades</b>\n\n"
        
        for i, trade in enumerate(trades, 1):
            message += f"<b>{i}. {trade['trader_name']}</b>\n"
            message += f"   📅 {trade['date']} at {trade['time']}\n"
            message += f"   📊 {trade['market_title']}\n"
            message += f"   ✅ Outcome: {trade['outcome']}\n"
            message += f"   💰 Size: {trade['size']}\n\n"
        
        self.telegram.send_message(message)
    
    def send_statistics(self):
        """Send trade statistics."""
        stats = self.history.get_statistics()
        
        if stats['total_trades'] == 0:
            self.telegram.send_message("📊 No trades detected yet.")
            return
        
        message = "📈 <b>Trade Statistics</b>\n\n"
        message += f"📊 <b>Total Trades:</b> {stats['total_trades']}\n"
        message += f"📅 <b>Today:</b> {stats['today_trades']}\n\n"
        message += "<b>By Trader:</b>\n"
        
        for trader, count in stats['traders'].items():
            message += f"  • {trader}: {count} trades\n"
        
        if stats['first_trade']:
            first = datetime.fromisoformat(stats['first_trade']).strftime("%Y-%m-%d %H:%M")
            message += f"\n🕐 <b>First Trade:</b> {first}\n"
        
        if stats['last_trade']:
            last = datetime.fromisoformat(stats['last_trade']).strftime("%Y-%m-%d %H:%M")
            message += f"🕐 <b>Last Trade:</b> {last}"
        
        self.telegram.send_message(message)
    
    def send_today_trades(self):
        """Send today's trades."""
        today = datetime.now().strftime("%Y-%m-%d")
        trades = self.history.get_trades_by_date(today)
        
        if not trades:
            self.telegram.send_message(f"📅 No trades detected today ({today})")
            return
        
        message = f"📅 <b>Today's Trades ({today})</b>\n\n"
        
        for i, trade in enumerate(trades, 1):
            message += f"<b>{i}. {trade['trader_name']}</b> at {trade['time']}\n"
            message += f"   📊 {trade['market_title']}\n"
            message += f"   ✅ {trade['outcome']} | 💰 {trade['size']}\n\n"
        
        self.telegram.send_message(message)
    
    def send_trader_history(self, trader_name: str):
        """Send history for specific trader."""
        trades = self.history.get_trades_by_trader(trader_name, limit=10)
        
        if not trades:
            self.telegram.send_message(f"No trades found for trader: {trader_name}")
            return
        
        message = f"👤 <b>{trader_name} - Last {len(trades)} Trades</b>\n\n"
        
        for i, trade in enumerate(trades, 1):
            message += f"<b>{i}.</b> {trade['date']} at {trade['time']}\n"
            message += f"   📊 {trade['market_title']}\n"
            message += f"   ✅ {trade['outcome']} | 💰 {trade['size']}\n\n"
        
        self.telegram.send_message(message)
    
    def send_status(self):
        """Send bot status."""
        message = "🤖 <b>Bot Status</b>\n\n"
        message += f"✅ <b>Running:</b> {'Yes' if self.running else 'No'}\n"
        message += f"👀 <b>Monitoring:</b> {len(self.trader_names)} traders\n\n"
        message += "<b>Traders:</b>\n"
        
        for wallet, name in self.trader_names.items():
            message += f"  • {name}\n"
        
        stats = self.history.get_statistics()
        message += f"\n📊 <b>Total Trades Detected:</b> {stats['total_trades']}\n"
        message += f"📅 <b>Today:</b> {stats['today_trades']}"
        
        self.telegram.send_message(message)
    
    def process_updates(self):
        """Process incoming Telegram updates (commands)."""
        if not self.telegram.enabled:
            return
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram.bot_token}/getUpdates"
            params = {"offset": self.last_update_id + 1, "timeout": 10}
            
            response = requests.get(url, params=params, timeout=15)
            if response.status_code != 200:
                return
            
            data = response.json()
            if not data.get("ok"):
                return
            
            for update in data.get("result", []):
                self.last_update_id = update["update_id"]
                
                if "message" in update and "text" in update["message"]:
                    text = update["message"]["text"]
                    chat_id = update["message"]["chat"]["id"]
                    
                    if text.startswith("/"):
                        print(f"[Bot] Received command: {text}")
                        self.handle_command(text, str(chat_id))
        
        except Exception as e:
            print(f"[Bot] Error processing updates: {e}")
    
    def command_listener(self):
        """Background thread to listen for commands."""
        while self.running:
            self.process_updates()
            time.sleep(2)  # Check for commands every 2 seconds
    
    def run(self):
        """Run the interactive bot."""
        try:
            self.running = True
            
            # Discover top traders
            print("\n📍 Step 1: Discovering Top Traders")
            print("-" * 60)
            traders = self.trader_discovery.discover_top_traders()
            trader_wallets = [t["wallet"] for t in traders]
            
            if not trader_wallets:
                print("❌ No traders found matching criteria. Exiting.")
                return
            
            # Store trader names
            for trader in traders:
                self.trader_names[trader["wallet"]] = trader["name"]
            
            # Send startup notification
            trader_names = [t["name"] for t in traders]
            self.telegram.send_startup_message(len(traders), trader_names)
            self.send_help_message()
            
            # Start command listener thread
            print("\n📍 Step 2: Starting Command Listener")
            print("-" * 60)
            command_thread = threading.Thread(target=self.command_listener, daemon=True)
            command_thread.start()
            print("✅ Command listener started")
            
            # Initialize position monitor
            print("\n📍 Step 3: Starting Position Monitoring")
            print("-" * 60)
            self.position_monitor = PositionMonitor(
                trader_wallets=trader_wallets,
                poll_interval=self.config['monitoring']['poll_interval']
            )
            
            print(f"📱 Telegram: ENABLED with interactive commands")
            print(f"🔄 Poll interval: {self.config['monitoring']['poll_interval']}s")
            print("\n🚀 Bot is running. Use /help in Telegram for commands. Press Ctrl+C to stop.\n")
            
            # Start monitoring
            self.position_monitor.start_monitoring(callback=self.on_new_position)
            
        except KeyboardInterrupt:
            print("\n\n🛑 Bot stopped by user")
            self.running = False
            if self.telegram.enabled:
                self.telegram.send_message("🛑 <b>Bot Stopped</b>\n\nMonitoring has been stopped.")
        except Exception as e:
            print(f"\n❌ Error: {e}")
            self.running = False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Interactive Polymarket Telegram Bot")
    parser.add_argument("--config", default="config.yaml", help="Path to config file")
    
    args = parser.parse_args()
    
    # Run bot
    bot = InteractiveTelegramBot(config_path=args.config)
    bot.run()


if __name__ == "__main__":
    main()
