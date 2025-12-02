import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
    BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY')
    
    # 🔥 CONFIGURAÇÃO VOLÁTIL - DOGEUSDT
    INITIAL_CAPITAL = 1.0
    MIN_TRADING_AMOUNT = 1.0
    MAX_POSITION_PERCENT = 1.0  # 🔴 100% do capital
    
    # 🎯 TAKE PROFIT DINÂMICO
    BASE_TAKE_PROFIT = 0.0035  # 0.35% base
    VOLATILITY_MULTIPLIER = 1.5
    
    # 🛑 STOP LOSS DINÂMICO
    BASE_STOP_LOSS = 0.010  # 1.0% base
    SL_TIGHTEN_FACTOR = 0.7
    
    # ⚡ MONITORAMENTO RÁPIDO
    UPDATE_INTERVAL = 1000  # 1 segundo
    
    # 💰 TAXAS
    TAKER_FEE = 0.001  # 0.1%
    ESTIMATED_SPREAD = 0.0003  # 0.03% de spread
    
    # 🎯 PARÂMETROS DE ENTRADA VOLÁTEIS
    ENTRY_SCORE_THRESHOLD = 0.35  # REDUZIDO para mercados voláteis
    MIN_CONFIRMATIONS = 2  # Menos confirmações necessárias
    FAST_ENTRY_ENABLED = True
    
    # 📊 ANÁLISE
    CANDLE_COUNT_FAST = 30  # Para análise rápida
    CANDLE_COUNT_SLOW = 100  # Para gráficos
    
    # 🎯 CONFIGURAÇÃO ESPECÍFICA DOGEUSDT
    SYMBOLS_TO_MONITOR = ['DOGEUSDT']
    
    # ⏰ TIMEFRAMES
    FAST_TIMEFRAME = '1m'  # Para análise
    STRUCTURE_TIMEFRAME = '5m'  # Para estrutura
    
    # PARÂMETROS DOGE
    DOGE_TAKE_PROFIT = 0.0035  # 0.35% para DOGE
    DOGE_STOP_LOSS = 0.020    # 2.0% para DOGE
    DOGE_MIN_DIP = 1.5        # Dip mínimo de 1.5%
    DOGE_MAX_DIP = 10.0       # Dip máximo de 10%
    DOGE_SUPPORT_DISTANCE = 2.0  # Máximo 2% de suporte
    
    # QUANTIDADE DOGE
    DOGE_MIN_QTY = 1.0
    DOGE_STEP_SIZE = 1.0
    
    # 🔧 MODO
    TESTNET_MODE = os.getenv('TESTNET_MODE', 'False').lower() == 'true'
    
    @classmethod
    def validate_config(cls):
        if not cls.BINANCE_API_KEY or not cls.BINANCE_SECRET_KEY:
            print("❌ ERRO: Chaves API não configuradas!")
            print("👉 Crie um arquivo .env com:")
            print("BINANCE_API_KEY=sua_chave_real")
            print("BINANCE_SECRET_KEY=sua_secret_real") 
            print("TESTNET_MODE=False")
            return False
        
        if cls.TESTNET_MODE:
            print("🔧 MODO: TESTNET (Sem taxas reais)")
        else:
            print("🚨 MODO: PRODUÇÃO (Cuidado: Taxas reais!)")
            print("⚠️  BOTÃO DE EMERGÊNCIA DISPONÍVEL PARA VENDAS IMEDIATAS")
            
        return True