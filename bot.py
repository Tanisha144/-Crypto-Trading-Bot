from dataclasses import dataclass
from typing import Optional, Dict, Any
import os
from binance import Client
from .logger_setup import get_logger

TESTNET_FUTURES_BASE_URL = "https://testnet.binancefuture.com"

@dataclass
class OrderResult:
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None

class BasicBot:
    def __init__(self, api_key: str, api_secret: str, *, testnet: bool = True, base_url: Optional[str] = None, log_dir: str = "logs"):
        self.logger = get_logger("bot")
        self.api_logger = get_logger("api")
        self.testnet = testnet
        self.base_url = base_url or (TESTNET_FUTURES_BASE_URL if testnet else None)

        # Initialize client
        self.client = Client(api_key, api_secret, testnet=testnet)
        # Override base URL for USDT-M Futures Testnet explicitly
        if self.base_url:
            self.client.FUTURES_URL = self.base_url

        self.logger.info(f"Initialized BasicBot (testnet={self.testnet}, base_url={self.base_url})")

    # --- Helpers ---
    def validate_symbol(self, symbol: str) -> bool:
        try:
            info = self.client.futures_exchange_info()
            symbols = {s["symbol"] for s in info["symbols"] if s["status"] == "TRADING"}
            return symbol.upper() in symbols
        except Exception as e:
            self.logger.exception("Failed to fetch exchange info for symbol validation")
            return False

    def set_leverage(self, symbol: str, leverage: int) -> OrderResult:
        try:
            self.api_logger.info(f"REQ set_leverage | symbol={symbol} leverage={leverage}")
            resp = self.client.futures_change_leverage(symbol=symbol, leverage=leverage)
            self.api_logger.info(f"RES set_leverage | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR set_leverage")
            return OrderResult(False, {}, str(e))

    def set_margin_type(self, symbol: str, margin_type: str = "CROSSED") -> OrderResult:
        try:
            self.api_logger.info(f"REQ set_margin_type | symbol={symbol} marginType={margin_type}")
            resp = self.client.futures_change_margin_type(symbol=symbol, marginType=margin_type)
            self.api_logger.info(f"RES set_margin_type | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR set_margin_type")
            return OrderResult(False, {}, str(e))

    # --- Order placement ---
    def place_market_order(self, symbol: str, side: str, quantity: float, reduce_only: bool=False) -> OrderResult:
        try:
            params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": "MARKET",
                "quantity": quantity,
                "reduceOnly": "true" if reduce_only else "false",
            }
            self.api_logger.info(f"REQ futures_create_order | {params}")
            resp = self.client.futures_create_order(**params)
            self.api_logger.info(f"RES futures_create_order | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR place_market_order")
            return OrderResult(False, {}, str(e))

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float, tif: str="GTC", reduce_only: bool=False) -> OrderResult:
        try:
            params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": "LIMIT",
                "timeInForce": tif,
                "quantity": quantity,
                "price": price,
                "reduceOnly": "true" if reduce_only else "false",
            }
            self.api_logger.info(f"REQ futures_create_order | {params}")
            resp = self.client.futures_create_order(**params)
            self.api_logger.info(f"RES futures_create_order | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR place_limit_order")
            return OrderResult(False, {}, str(e))

    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float, tif: str="GTC", working_type: str="MARK_PRICE", reduce_only: bool=False) -> OrderResult:
        """Bonus: STOP (stop-limit) order for UM Futures. Requires price + stopPrice."""
        try:
            params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": "STOP",
                "timeInForce": tif,
                "quantity": quantity,
                "price": price,
                "stopPrice": stop_price,
                "workingType": working_type,
                "reduceOnly": "true" if reduce_only else "false",
            }
            self.api_logger.info(f"REQ futures_create_order | {params}")
            resp = self.client.futures_create_order(**params)
            self.api_logger.info(f"RES futures_create_order | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR place_stop_limit_order")
            return OrderResult(False, {}, str(e))

    # --- Query helpers ---
    def get_positions(self, symbol: Optional[str] = None):
        try:
            if symbol:
                pos = self.client.futures_position_information(symbol=symbol.upper())
            else:
                pos = self.client.futures_position_information()
            return OrderResult(True, {"positions": pos})
        except Exception as e:
            self.api_logger.exception("ERR get_positions")
            return OrderResult(False, {}, str(e))

    def get_balance(self):
        try:
            bal = self.client.futures_account_balance()
            return OrderResult(True, {"balance": bal})
        except Exception as e:
            self.api_logger.exception("ERR get_balance")
            return OrderResult(False, {}, str(e))

    def cancel_all(self, symbol: str):
        try:
            self.api_logger.info(f"REQ cancel_all | symbol={symbol}")
            resp = self.client.futures_cancel_all_open_orders(symbol=symbol.upper())
            self.api_logger.info(f"RES cancel_all | {resp}")
            return OrderResult(True, resp)
        except Exception as e:
            self.api_logger.exception("ERR cancel_all")
            return OrderResult(False, {}, str(e))
