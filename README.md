# 🤖 Polymarket Copy-Trading Bot

Get instant Telegram alerts when elite Polymarket traders (100% win rate) make new positions. Track their trades, view history, and copy their strategies!

**Live Bot:** [@okaytradexbot](https://t.me/okaytradexbot)

## ✨ Features

- 📊 **Monitor 100% Win Rate Traders** - Track elite performers like Len9311238 ($8.7M profit) and PrincessCaro ($6M profit)
- 📱 **Instant Telegram Alerts** - Get notified the moment they make a new trade
- 📈 **Human-Readable Market Names** - See actual market titles, not just IDs
- 🔗 **Clickable Links** - Direct links to markets on Polymarket
- 📜 **Trade History** - View past trades with dates, times, and outcomes
- 📊 **Interactive Commands** - Query statistics and history via Telegram
- 🔒 **Safe & Secure** - No private keys needed for monitoring

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/polymarket-copy-bot.git
cd polymarket-copy-bot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create Telegram Bot

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow instructions
3. Copy your bot token

### 4. Get Your Chat ID

1. Start chat with your new bot
2. Send any message
3. Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
4. Copy your chat ID from the response

### 5. Configure Bot

```bash
cp .env.example .env
nano .env
```

Add your credentials:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 6. Run Bot

```bash
python3 telegram_bot_interactive.py
```

## 📱 Telegram Commands

Once running, use these commands in Telegram:

- `/history` - View last 10 trades with dates
- `/history 20` - View last 20 trades
- `/today` - View all today's trades
- `/trader Len9311238` - View specific trader's history
- `/stats` - Overall statistics
- `/status` - Bot status
- `/help` - Show all commands

## 📊 Example Notification

```
🔔 NEW TRADE ALERT!

👤 Trader: Len9311238
💯 Win Rate: 100%
🕐 Time: 2026-02-09 14:30:15

Position #1:
  📊 Market: Will Bitcoin reach $100k in 2026?
  ✅ Outcome: YES
  💰 Size: 500
  🔗 Open on Polymarket

⚡ Copy this trade on Polymarket now!
```

## ⚙️ Configuration

Edit `config.yaml` to customize:

```yaml
trader_selection:
  min_win_rate: 100      # Only 100% win rate traders
  min_positions: 50      # Minimum historical trades
  max_traders: 10        # Max traders to monitor

monitoring:
  poll_interval: 30      # Check every 30 seconds
```

## 🎯 How It Works

1. **Bot monitors** top Polymarket traders via Data API
2. **Detects new positions** every 30 seconds
3. **Fetches market names** from Gamma API
4. **Sends Telegram alert** with full details
5. **Saves to history** for later viewing
6. **You manually copy** the trade on Polymarket

## 📁 Project Structure

```
polymarket-copy-bot/
├── telegram_bot_interactive.py  # Main bot (run this)
├── trader_discovery.py          # Find top traders
├── position_monitor.py          # Monitor positions
├── telegram_notifier.py         # Send notifications
├── market_info.py               # Fetch market names
├── trade_history.py             # Store trade history
├── config.yaml                  # Configuration
├── .env.example                 # Environment template
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

## 🔧 Advanced Usage

### Test with Sample Data

```bash
python3 add_sample_trades.py
```

This adds 15 sample trades to test the `/history`, `/stats`, and `/today` commands.

### Monitor-Only Mode

Run without Telegram (console output only):

```bash
python3 polymarket_bot.py --monitor-only
```

## 🛡️ Safety & Privacy

- ✅ **No private keys required** - Bot only monitors, doesn't trade
- ✅ **No wallet access** - You control all trades manually
- ✅ **Free APIs** - Uses Polymarket's public APIs
- ✅ **Open source** - Review all code before running

## 📈 Monitored Traders

Currently tracking traders with **100% win rates** and **50+ positions**:

- **Len9311238** - 100% win rate, 87 positions, $8.7M profit
- **PrincessCaro** - 100% win rate, 67 positions, $6M profit

## 🤝 Contributing

Contributions welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## ⚠️ Disclaimer

This bot is for **informational purposes only**. Past performance does not guarantee future results. Always do your own research before making any trades. The developers are not responsible for any trading losses.

## 📄 License

MIT License - See LICENSE file for details

## 💬 Support

- **Live Bot:** [@okaytradexbot](https://t.me/okaytradexbot)
- **Issues:** [GitHub Issues](https://github.com/yourusername/polymarket-copy-bot/issues)
- **Admin:** [@techdaox](https://t.me/techdaox)

---

**Made with ❤️ for the Polymarket community**

⭐ Star this repo if you find it useful!
