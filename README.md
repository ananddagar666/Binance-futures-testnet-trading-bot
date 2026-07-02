# Binance Futures Testnet Trading Bot

A simplified Python trading bot for placing `MARKET` and `LIMIT` orders on Binance USD-M Futures Testnet.

The project uses direct REST API calls, HMAC SHA256 request signing, CLI input validation, log-file tracking, and exception handling. It also includes an optional Tkinter desktop UI.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet
- Supports both `BUY` and `SELL`
- Accepts user input through a CLI built with `argparse`
- Validates symbol, side, order type, quantity, and limit price
- Prints order request summary before sending the order
- Prints response details: `orderId`, `status`, `executedQty`, and `avgPrice`
- Shows clear success and failure messages
- Logs API requests, responses, validation errors, API errors, and network errors
- Uses separate files for API client, order logic, validation, logging, CLI, and UI

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  ui.py
  README.md
  requirements.txt
  .env.example
  .gitignore
  logs/
    sample_market_order.log
    sample_limit_order.log
```

## Requirements

- Python 3.10 
- Binance Futures Testnet account
- Binance Futures Testnet API key and secret

This project uses only Python standard-library modules, so no third-party package is required.

## Setup

### 1. Open The Project Folder

```bash
cd trading_bot
```

### 2. Create A Virtual Environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Requirements

```bash
pip install -r requirements.txt
```

The file is dependency-free, but this command is included for a normal project setup flow.

### 4. Create `.env`

Copy the example file:

Windows:

```bash
copy .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=wBSNIGkwna0v9U4VQC1KriNRnoNRjv1ab0CsugWLoKueEz5YLnh4gnez4crlKLaI
BINANCE_API_SECRET=m7cd5CRfhWwi252uGxG3jhf82VuL6thXGthHyf9xQGgpYn6GujTzpmUV8dZdQ7Cl
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

Do not push `.env` to GitHub.

## How To Run

Run all commands from the project root, where `cli.py` is located.

### MARKET BUY Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET SELL Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT BUY Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### LIMIT SELL Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

For `LIMIT` orders, the app automatically sends:

```text
timeInForce=GTC
```

## Optional UI

Run the desktop UI:

```bash
python ui.py
```

The UI uses the same backend logic as the CLI:

- `bot/validators.py` validates input
- `bot/orders.py` builds the order payload
- `bot/client.py` sends the signed Binance request
- `bot/logging_config.py` writes logs

## Example Successful Output

```text
Order Request Summary
---------------------
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.001

Order Response
--------------
Order ID: 123456789
Status: FILLED
Executed Qty: 0.001
Avg Price: 61250.10
Client Order ID: sampleMarketOrder

SUCCESS: Order placed successfully.
```

## Example Validation Error

Command:

```bash
python cli.py --symbol BTCUSDT --side HOLD --type MARKET --quantity 0.001
```

Output:

```text
FAILURE: Invalid input. Side must be BUY or SELL.
```

## Logging

Runtime logs are written to:

```text
logs/trading_bot.log
```

Included sample logs:

```text
logs/sample_market_order.log
logs/sample_limit_order.log
```

The log file records:

- API request method and endpoint
- Request parameters, excluding signature and secret
- Binance response status code
- Binance response payload
- Validation errors
- API errors
- Network failures

## Error Handling

The app handles:

- Invalid side, order type, quantity, price, or symbol
- Missing API credentials
- Binance API errors
- Network failures
- Unexpected runtime errors

Common Binance errors:

```text
Invalid API-key
```

Use a valid Binance Futures Testnet API key.

```text
Insufficient balance
```

Add testnet funds to your Futures Testnet account.

```text
Timestamp for this request is outside of the recvWindow
```

The client fetches Binance server time before placing orders to reduce this issue. If it still appears, sync your computer clock.

## Assumptions

- The app is for Binance USD-M Futures Testnet only.
- The configured base URL is `https://testnet.binancefuture.com`.
- The account has enough testnet balance.
- `MARKET` orders do not use price.
- `LIMIT` orders require price and use `GTC`.

## Submission Notes

Submit these files:

```text
bot/
cli.py
ui.py
README.md
requirements.txt
.env.example
.gitignore
logs/sample_market_order.log
logs/sample_limit_order.log
```

Do not submit:

```text
.env
real API keys
secret keys
__pycache__/
```

