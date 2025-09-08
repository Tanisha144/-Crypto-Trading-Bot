# Simplified Binance USDT-M Futures Testnet Trading Bot (Python)

This is a small, well-structured trading bot that places **MARKET**, **LIMIT**, and **STOP-LIMIT** orders on **Binance Futures Testnet (USDT-M)**. It provides a clean **CLI**, robust **logging**, and basic account utilities.

---

## Features

- ✅ Uses official `python-binance` SDK (REST)
- ✅ Targets **USDT-M Futures Testnet** (`https://testnet.binancefuture.com`)
- ✅ Place **MARKET**, **LIMIT**, and **STOP-LIMIT** (bonus) orders
- ✅ Supports **BUY** and **SELL**
- ✅ CLI input validation + pretty output
- ✅ Logging of requests, responses, and errors (`logs/`)
- ✅ Helpers: set leverage, set margin type, balances, positions, cancel all orders

---

## Quickstart

1) **Create a Binance Futures Testnet account** and generate API keys.  
   Testnet base URL: `https://testnet.binancefuture.com`

2) **Clone** this project and install deps (Python 3.10+ recommended):

```bash
pip install -r requirements.txt
```

3) **Configure credentials** – copy `.env.example` to `.env` and fill:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_secret_here
BASE_URL=https://testnet.binancefuture.com
SYMBOL=BTCUSDT
```

4) **Run CLI** (examples below).

> Windows users can prefix commands with `python` instead of `./` if needed.

---

## CLI Usage

```bash
# PLACE A MARKET BUY
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# PLACE A LIMIT SELL
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 80000 --tif GTC

# BONUS: PLACE A STOP-LIMIT (trigger at 70000, limit 69950)
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --qty 0.001 --stop-price 70000 --price 69950 --tif GTC

# SET LEVERAGE AND MARGIN TYPE
python cli.py leverage --symbol BTCUSDT --leverage 5
python cli.py margin --symbol BTCUSDT --type ISOLATED

# VIEW BALANCE / POSITIONS
python cli.py balance
python cli.py positions
python cli.py positions --symbol BTCUSDT

# CANCEL ALL OPEN ORDERS FOR A SYMBOL
python cli.py cancel-all --symbol BTCUSDT
```

**Notes**

- The CLI defaults to **testnet**. To use live (not recommended), add `--live` and ensure your base URL is correct.
- All requests & responses are logged to `logs/api.log`. General bot events go to `logs/bot.log`.

---

## Project Structure

```
binance_futures_bot/
├─ bot.py               # BasicBot class (reusable library)
├─ cli.py               # Command-line interface (user I/O)
├─ logger_setup.py      # Rotating file logging
├─ __init__.py
├─ requirements.txt
├─ .env.example
└─ logs/                # log files created at runtime
```

---

## Why this design?

- **Separation of concerns:** `bot.py` is importable in other apps/tests, while `cli.py` is the thin I/O layer.
- **Observability:** Every API call logs the request parameters and raw JSON response for auditability.
- **Safety first:** Input validation for order types and required fields.
- **Extensible:** Add more advanced order types (e.g., `TAKE_PROFIT`, `TRAILING_STOP_MARKET`) with the same pattern.

---

## FAQ

**Q: How do I activate my USDT-M futures account if I get an *inactive* error?**  
A: Transfer any small amount of asset to your USDT-M Futures account on testnet to activate it.

**Q: Does OCO work on Futures?**  
A: OCO is a Spot feature. For Futures, use `STOP`, `TAKE_PROFIT`, or `TRAILING_STOP_MARKET` orders.

---

## Submission

- Push this folder to GitHub (public or a shareable private link).
- Send links + your resume + the `logs/` files generated during testing to the emails provided in the task description.
- Subject: **"Junior Python Developer – Crypto Trading Bot"**

Good luck 🚀
