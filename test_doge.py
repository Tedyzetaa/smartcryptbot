# test_doge.py
from binance_client import BinanceClient
from config import Config

def test_doge_trading():
    print("🧪 Testando DOGEUSDT com $2...")
    
    client = BinanceClient()
    
    # Verifica saldo
    balance = client.get_usdt_balance()
    print(f"💰 Saldo USDT: ${balance:.6f}")
    
    # Verifica preço do DOGE
    price_info = client.get_symbol_price('DOGEUSDT')
    current_price = float(price_info['price'])
    print(f"💵 Preço DOGE: ${current_price:.6f}")
    
    # Calcula quantidade possível
    investment = balance * 0.9  # 90% do saldo
    quantity = int(investment / current_price)  # Quantidade inteira
    actual_investment = quantity * current_price
    
    print(f"📊 Quantidade possível: {quantity:.0f} DOGE")
    print(f"💰 Investimento: ${actual_investment:.6f}")
    
    if actual_investment >= 1.0:
        print("✅ VIÁVEL para trading!")
    else:
        print("❌ Não viável - valor muito baixo")

if __name__ == "__main__":
    test_doge_trading()