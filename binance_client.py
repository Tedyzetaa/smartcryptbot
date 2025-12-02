import os
import hmac
import hashlib
import time
import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        self.testnet = os.getenv('TESTNET_MODE', 'False').lower() == 'true'
        
        if self.testnet:
            self.client = Client(self.api_key, self.secret_key, testnet=True)
            logger.info("🎯 Cliente Binance TESTNET inicializado")
        else:
            self.client = Client(self.api_key, self.secret_key)
            logger.info("🎯 Cliente Binance PRODUÇÃO inicializado")
            logger.warning("⚠️  MODO PRODUÇÃO - CUIDADO: TRANSACÕES REAIS!")
            
        self.last_request_time = 0
        self.min_interval = 0.1

    def _rate_limit(self):
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_interval:
            time.sleep(self.min_interval - time_since_last)
        self.last_request_time = time.time()

    def get_usdt_balance(self):
        try:
            self._rate_limit()
            account = self.client.get_account()
            for balance in account['balances']:
                if balance['asset'] == 'USDT':
                    usdt_balance = float(balance['free'])
                    logger.info(f"💰 Saldo USDT: {usdt_balance:.8f}")
                    return usdt_balance
            return 0.0
        except Exception as e:
            logger.error(f"❌ Erro ao obter saldo USDT: {e}")
            return 0.0

    def get_symbol_price(self, symbol):
        try:
            self._rate_limit()
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return ticker
        except Exception as e:
            logger.error(f"❌ Erro ao obter preço de {symbol}: {e}")
            return None

    def get_klines(self, symbol, interval, limit=100):
        try:
            self._rate_limit()
            klines = self.client.get_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            
            if not klines:
                logger.warning(f"⚠️  Nenhuma kline retornada para {symbol}")
                return None
                
            logger.info(f"📊 {len(klines)} klines obtidas para {symbol} ({interval})")
            return klines
            
        except Exception as e:
            logger.error(f"❌ Erro ao obter klines de {symbol}: {e}")
            return None

    def place_market_order(self, symbol, side, quantity):
        try:
            self._rate_limit()
            
            symbol_info = self.client.get_symbol_info(symbol)
            if not symbol_info:
                logger.error(f"❌ Não foi possível obter info do símbolo {symbol}")
                return None
                
            step_size = 1.0
            min_qty = 1.0
            
            quantity = float(int(quantity))
            
            if quantity < min_qty:
                logger.error(f"❌ Quantidade {quantity} abaixo do mínimo {min_qty}")
                return None

            logger.info(f"🎯 Tentando ordem: {side} {quantity} {symbol}")
            
            order = self.client.order_market(
                symbol=symbol,
                side=side,
                quantity=quantity
            )
            
            logger.info(f"✅ Ordem executada: {order['orderId']}")
            return order
                
        except Exception as e:
            logger.error(f"❌ Erro na ordem {side}: {e}")
            return None

    def get_my_trades(self, symbol, limit=50):
        try:
            self._rate_limit()
            trades = self.client.get_my_trades(symbol=symbol, limit=limit)
            return trades
        except Exception as e:
            logger.error(f"❌ Erro ao obter trades de {symbol}: {e}")
            return None

    def get_account_info(self):
        try:
            self._rate_limit()
            return self.client.get_account()
        except Exception as e:
            logger.error(f"❌ Erro ao obter info da conta: {e}")
            return None