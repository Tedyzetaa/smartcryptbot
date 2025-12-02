# test_connection.py
from binance_client import BinanceClient
from config import Config
import logging

logging.basicConfig(level=logging.INFO)

def test_binance_connection():
    print("🧪 Testando conexão com Binance...")
    
    if not Config.validate_config():
        print("❌ Configuração inválida")
        return False
    
    try:
        client = BinanceClient()
        
        # Testa conexão básica
        if not client.test_connection():
            return False
        
        # Testa símbolos
        print("\n🔍 Testando símbolos...")
        for symbol in Config.SYMBOLS_TO_MONITOR:
            price = client.get_symbol_price(symbol)
            if price and price['price'] != '0':
                print(f"✅ {symbol}: ${float(price['price']):.6f}")
            else:
                print(f"❌ {symbol}: Símbolo inválido")
        
        # Testa saldo
        print("\n💰 Testando saldo...")
        balance = client.get_usdt_balance()
        print(f"Saldo USDT: ${balance:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        return False

if __name__ == "__main__":
    if test_binance_connection():
        print("\n🎉 Todos os testes passaram! Agora execute main.py")
    else:
        print("\n💥 Testes falharam. Verifique sua configuração.")