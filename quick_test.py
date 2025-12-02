# quick_test.py
from binance_client import BinanceClient
from trading_bot import SmartTradingBot
from config import Config
import logging

logging.basicConfig(level=logging.INFO)

def quick_test():
    print("🧪 Teste Rápido do Bot...")
    
    try:
        # Testa conexão
        client = BinanceClient()
        if client.test_connection():
            print("✅ Conexão com Binance: OK")
        else:
            print("❌ Conexão com Binance: FALHA")
            return
        
        # Testa saldo
        balance = client.get_usdt_balance()
        print(f"💰 Saldo USDT: ${balance:.6f}")
        
        if balance >= Config.MIN_TRADING_AMOUNT:
            print("✅ Saldo suficiente: OK")
        else:
            print("❌ Saldo insuficiente")
            return
        
        # Testa análise
        bot = SmartTradingBot()
        print("🔍 Executando análise...")
        best_symbol, analysis = bot.run_analysis()
        
        if best_symbol:
            print(f"✅ Análise: OK - Melhor símbolo: {best_symbol}")
            print("📊 Resultados da análise:")
            for symbol, data in analysis.items():
                print(f"   {symbol}: Score {data.get('score', 0):.2f}, Sinal: {data.get('signal', 'HOLD')}")
        else:
            print("❌ Análise: Nenhuma oportunidade encontrada")
            print("💡 Isso é normal - o bot é conservador")
        
        print("\n🎯 Bot pronto para operar!")
        print("💡 O bot só executará trades quando encontrar oportunidades com score alto")
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

if __name__ == "__main__":
    quick_test()