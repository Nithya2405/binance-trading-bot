# Binance Futures Trading Bot

A command-line trading bot for Binance Futures Testnet, built in Python.
Supports MARKET and LIMIT orders with full input validation, structured logging, and clean error handling.

---

## Features

- Place **MARKET** and **LIMIT** orders via CLI
- Supports **BUY** and **SELL** on any Futures symbol
- Input validation with clear error messages before any API call
- Structured logging to console and rotating log file
- Custom exception hierarchy for clean error handling
- Testnet-safe by default — one config toggle for live trading
- 31 unit tests covering all validation logic

---

## Project Structure

```
binance-trading-bot/
├── bot/
│   ├── __init__.py        # Package marker
│   ├── config.py          # Environment loading & constants
│   ├── exceptions.py      # Custom exception classes
│   ├── logger.py          # Logging configuration
│   ├── validator.py       # CLI input validation
│   ├── client.py          # Binance client wrapper
│   └── order_manager.py   # Order placement logic
├── logs/
│   └── trading_bot.log    # Auto-generated on first run
├── tests/
│   ├── conftest.py        # Test environment setup
│   └── test_validator.py  # Unit tests (31 tests)
├── .env.example           # Environment variable template
├── .gitignore
├── main.py                # CLI entrypoint
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/binance-trading-bot.git
cd binance-trading-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your Binance Futures Testnet credentials:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
USE_TESTNET=true
```

> Get testnet credentials at: https://testnet.binancefuture.com

---

## Usage

### Market Order

```bash
# Buy 0.001 BTC at market price
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Sell 0.01 ETH at market price
python main.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit Order

```bash
# Buy 0.001 BTC when price reaches 45000
python main.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000.00

# Sell 0.01 ETH when price reaches 3000
python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000.00
```

### Help

```bash
python main.py --help
```

---

## Example Output

```
==================================================
  ORDER PLACED SUCCESSFULLY
==================================================
{
  "order_id": 3279567891,
  "symbol": "BTCUSDT",
  "side": "BUY",
  "type": "MARKET",
  "status": "FILLED",
  "quantity": "0.001",
  "price": "0",
  "avg_price": "43521.40",
  "time": 1705320721345
}
==================================================
```

---

## Running Tests

```bash
pytest tests/ -v
```

Expected output: **31 passed**

---

## Architecture

```
CLI Input (main.py)
      │
      ▼
Validation Layer (validator.py)
      │  Raises OrderValidationError on bad input
      ▼
Binance Client (client.py)
      │  Raises BinanceClientError on auth/network failure
      ▼
Order Manager (order_manager.py)
      │  Raises BinanceClientError on API rejection
      ▼
Formatted Result → Console + Log file
```

**Design decisions:**
- `config.py` validates required env vars at startup, not mid-execution
- Custom exceptions (`OrderValidationError`, `BinanceClientError`) make error handling explicit and testable
- `main.py` is a thin orchestrator — all logic lives in dedicated modules
- Logging uses `RotatingFileHandler` (5MB max, 3 backups) to prevent unbounded disk usage

---

## Error Handling

| Error Type | Cause | Exit Code |
|---|---|---|
| `OrderValidationError` | Invalid CLI input | 1 |
| `BinanceClientError` | Auth failure, bad API call, network error | 1 |
| `EnvironmentError` | Missing `.env` credentials | 1 |

---

## Tech Stack

| Library | Version | Purpose |
|---|---|---|
| `python-binance` | 1.0.19 | Binance API client |
| `python-dotenv` | 1.0.0 | Environment variable loading |
| `pytest` | 8.0.0 | Unit testing |

---

## License

MIT
