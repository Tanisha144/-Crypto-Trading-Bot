#!/usr/bin/env python3
import os
import sys
import argparse
import json
from tabulate import tabulate
from dotenv import load_dotenv
from typing import Optional

# Local imports (support both package and script execution)
try:
    from bot import BasicBot
except ImportError:
    from .bot import BasicBot

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Simplified Binance USDT-M Futures Testnet Trading Bot (Market, Limit, Stop-Limit).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument("--api-key", help="Binance API key (falls back to BINANCE_API_KEY env var)")
    parser.add_argument("--api-secret", help="Binance API secret (falls back to BINANCE_API_SECRET env var)")
    parser.add_argument("--base-url", default=os.getenv("BASE_URL", "https://testnet.binancefuture.com"), help="REST base URL")
    parser.add_argument("--live", action="store_true", help="Use live environment (default is testnet)")

    sub = parser.add_subparsers(dest="command", required=True)

    # order subcommand
    p_order = sub.add_parser("order", help="Place an order (market, limit, stop-limit)")
    p_order.add_argument("--symbol", required=True, help="Trading symbol, e.g., BTCUSDT")
    p_order.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    p_order.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"], help="Order type")
    p_order.add_argument("--qty", type=float, required=True, help="Order quantity")
    p_order.add_argument("--price", type=float, help="Limit price (for LIMIT or STOP_LIMIT)")
    p_order.add_argument("--stop-price", type=float, help="Stop price (for STOP_LIMIT)")
    p_order.add_argument("--tif", default="GTC", choices=["GTC","IOC","FOK"], help="Time in force for LIMIT/STOP_LIMIT")
    p_order.add_argument("--reduce-only", action="store_true", help="Mark order as reduceOnly")

    # leverage and margin
    p_lev = sub.add_parser("leverage", help="Set leverage for a symbol")
    p_lev.add_argument("--symbol", required=True)
    p_lev.add_argument("--leverage", required=True, type=int)

    p_margin = sub.add_parser("margin", help="Set margin type for a symbol")
    p_margin.add_argument("--symbol", required=True)
    p_margin.add_argument("--type", required=True, choices=["CROSSED","ISOLATED"])

    # account helpers
    p_bal = sub.add_parser("balance", help="Show futures account balance")
    p_pos = sub.add_parser("positions", help="Show positions")
    p_pos.add_argument("--symbol", help="Optional symbol filter")

    p_cancel = sub.add_parser("cancel-all", help="Cancel all open orders for a symbol")
    p_cancel.add_argument("--symbol", required=True)

    return parser.parse_args(argv)

def load_keys(args) -> tuple[str, str]:
    # Load from .env if present
    load_dotenv()
    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("ERROR: API key/secret not provided. Use --api-key/--api-secret or set BINANCE_API_KEY/BINANCE_API_SECRET.", file=sys.stderr)
        sys.exit(2)
    return api_key, api_secret

def main(argv=None):
    args = parse_args(argv)
    api_key, api_secret = load_keys(args)

    bot = BasicBot(api_key, api_secret, testnet=not args.live, base_url=args.base_url)

    if args.command == "order":
        if not bot.validate_symbol(args.symbol):
            print(f"ERROR: Symbol {args.symbol} not found or not tradable.", file=sys.stderr)
            sys.exit(2)

        order_type = args.type.upper()
        side = args.side.upper()

        if order_type == "MARKET":
            res = bot.place_market_order(args.symbol, side, args.qty, reduce_only=args.reduce_only)
        elif order_type == "LIMIT":
            if args.price is None:
                print("ERROR: --price is required for LIMIT orders", file=sys.stderr)
                sys.exit(2)
            res = bot.place_limit_order(args.symbol, side, args.qty, price=args.price, tif=args.tif, reduce_only=args.reduce_only)
        elif order_type in ("STOP_LIMIT","STOP-LIMIT"):
            if args.price is None or args.stop_price is None:
                print("ERROR: --price and --stop-price are required for STOP_LIMIT orders", file=sys.stderr)
                sys.exit(2)
            res = bot.place_stop_limit_order(args.symbol, side, args.qty, price=args.price, stop_price=args.stop_price, tif=args.tif, reduce_only=args.reduce_only)
        else:
            print(f"ERROR: Unsupported order type {order_type}", file=sys.stderr)
            sys.exit(2)

        if res.success:
            print("Order placed successfully. Summary:")
            # Pretty table for key fields if present
            data = res.data
            fields = ["symbol","orderId","clientOrderId","side","type","status","origQty","executedQty","price","avgPrice","reduceOnly","timeInForce"]
            rows = []
            for f in fields:
                if f in data:
                    rows.append((f, data.get(f)))
            print(tabulate(rows, headers=["Field","Value"]))
            print("
Raw Response JSON:")
            print(json.dumps(data, indent=2))
            sys.exit(0)
        else:
            print("ERROR placing order:", res.error, file=sys.stderr)
            sys.exit(1)

    elif args.command == "leverage":
        res = bot.set_leverage(args.symbol, args.leverage)
        print(json.dumps(res.data if res.success else {"error": res.error}, indent=2))
        sys.exit(0 if res.success else 1)

    elif args.command == "margin":
        res = bot.set_margin_type(args.symbol, args.type)
        print(json.dumps(res.data if res.success else {"error": res.error}, indent=2))
        sys.exit(0 if res.success else 1)

    elif args.command == "balance":
        res = bot.get_balance()
        if res.success:
            print(tabulate(res.data["balance"], headers="keys"))
            sys.exit(0)
        else:
            print(res.error, file=sys.stderr)
            sys.exit(1)

    elif args.command == "positions":
        res = bot.get_positions(symbol=args.symbol)
        if res.success:
            positions = res.data["positions"]
            if not positions:
                print("No positions")
                sys.exit(0)
            # Filter relevant columns
            cols = ["symbol","positionAmt","entryPrice","leverage","unRealizedProfit","isolated","positionSide"]
            table = [{c: p.get(c) for c in cols} for p in positions]
            headers = cols
            # print table
            print(tabulate(table, headers=headers))
            sys.exit(0)
        else:
            print(res.error, file=sys.stderr)
            sys.exit(1)

    elif args.command == "cancel-all":
        res = bot.cancel_all(args.symbol)
        print(json.dumps(res.data if res.success else {"error": res.error}, indent=2))
        sys.exit(0 if res.success else 1)

if __name__ == "__main__":
    main()
