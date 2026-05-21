# Binance Futures Testnet Trading Bot

A Python CLI application for placing orders on [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

## Features

- Place **Market**, **Limit**, and **Stop-Market** orders
- Supports **BUY** and **SELL** sides
- Structured logging to `logs/bot.log` (all API requests/responses) and console (INFO summary)
- Full input validation with clear error messages
- Clean separation of API client, order logic, and CLI layers

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # HTTP + HMAC signing layer
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── logs/                  # Auto-created; contains bot.log
├── cli.py                 # Entry point
├── .env                   # API credentials (not committed)
├── README.md
└── requirements.txt
```

## Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Create a `.env` file in the project root:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

Get your keys from [https://testnet.binancefuture.com](https://testnet.binancefuture.com) → API Management.

## Running the bot

### Market order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

### Stop-Market order (bonus order type)

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 40000
```

### Help

```bash
python cli.py --help
```

## Sample output

```
────────────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
────────────────────────────────────────────────────────────

  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID     : 3822483950
  Status       : FILLED
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 67234.50
────────────────────────────────────────────────────────────

  ✓ Order placed successfully!
```

## Log files

Log files are written to `logs/bot.log`. Each run appends to this file.

Format:
```
2024-01-15 14:32:01 | DEBUG    | trading_bot.client | REQUEST  POST https://testnet.binancefuture.com/fapi/v1/order | params=...
2024-01-15 14:32:02 | DEBUG    | trading_bot.client | RESPONSE POST ... | status=200 body=...
2024-01-15 14:32:02 | INFO     | trading_bot.orders | MARKET order placed successfully | orderId=3822483950 status=FILLED
```

## Error handling

| Scenario | Behaviour |
|---|---|
| Invalid symbol/side/type | Clear error message, exit code 1 |
| Missing price for LIMIT | Validation error before any API call |
| API error (e.g. insufficient balance) | Prints Binance error code + message |
| Network failure | Human-readable network error message |
| Timeout | Timeout message, exit code 1 |

## Assumptions

- Testnet only — no real funds involved
- Quantity precision follows Binance testnet defaults (e.g. 0.001 BTC minimum)
- `timeInForce` defaults to `GTC` for LIMIT orders (standard behaviour)
- Python 3.8+ required