# check_minimums_v2.py
from binance_client import BinanceClient
from config import Config

def check_symbol_minimums_detailed():
    client = BinanceClient()
    
    print("🔍 Verificando TODOS os filtros de cada símbolo...")
    print("=" * 70)
    
    for symbol in Config.SYMBOLS_TO_MONITOR:
        try:
            info = client.client.get_symbol_info(symbol)
            if not info:
                continue
                
            print(f"\n📊 {symbol}:")
            
            # Preço atual
            price_info = client.get_symbol_price(symbol)
            current_price = float(price_info['price']) if price_info and 'price' in price_info else 0
            print(f"   💵 Preço atual: ${current_price:.8f}")
            
            # Mostra TODOS os filtros disponíveis
            print(f"   🔧 Filtros disponíveis:")
            for filter_obj in info['filters']:
                print(f"      {filter_obj['filterType']}: {filter_obj}")
            
            # Cálculo de viabilidade com $2
            if current_price > 0:
                # Para ordens market, geralmente o mínimo é $10-15
                min_order_value = 10.0  # Vamos assumir um mínimo conservador
                min_quantity = min_order_value / current_price
                
                # Ajusta para o step size
                lot_size = next((f for f in info['filters'] if f['filterType'] == 'LOT_SIZE'), None)
                if lot_size:
                    step_size = float(lot_size.get('stepSize', 1))
                    min_quantity = max(min_quantity, float(lot_size.get('minQty', 0)))
                    if step_size > 0:
                        min_quantity = (min_quantity // step_size) * step_size
                
                investment_needed = min_quantity * current_price
                print(f"   💰 Estimativa mínima: ${investment_needed:.6f}")
                
                if investment_needed <= 2.0:
                    print(f"   ✅ POSSIVELMENTE VIÁVEL com $2")
                    print(f"   📊 Qtd estimada: {min_quantity:.2f}")
                else:
                    print(f"   ❌ PROVAVELMENTE NÃO VIÁVEL com $2")
                    print(f"   💡 Necessário: ${investment_needed:.2f}")
                        
        except Exception as e:
            print(f"❌ Erro em {symbol}: {e}")

def test_order_minimums():
    """Testa o mínimo real tentando fazer uma ordem pequena"""
    print("\n🎯 Testando mínimos reais...")
    print("=" * 70)
    
    client = BinanceClient()
    
    # Símbolos mais promissores baseado no preço
    test_symbols = ['DOGEUSDT', 'TRXUSDT', 'ADAUSDT', 'XLMUSDT', 'ALGOUSDT']
    
    for symbol in test_symbols:
        try:
            price_info = client.get_symbol_price(symbol)
            current_price = float(price_info['price'])
            
            print(f"\n🧪 Testando {symbol} (Preço: ${current_price:.6f})")
            
            # Tenta calcular quantidade para $5 (mais seguro)
            investment = 5.0
            quantity = investment / current_price
            
            # Ajusta para step size
            info = client.client.get_symbol_info(symbol)
            lot_size = next((f for f in info['filters'] if f['filterType'] == 'LOT_SIZE'), None)
            if lot_size:
                step_size = float(lot_size.get('stepSize', 1))
                if step_size > 0:
                    quantity = (quantity // step_size) * step_size
            
            print(f"   💰 Tentando compra de {quantity:.2f} unidades (${quantity * current_price:.2f})")
            
            # NOTA: Não vamos executar a ordem real, só calcular
            if quantity * current_price >= 10.0:  # Mínimo típico da Binance
                print(f"   ✅ VALOR SUFICIENTE: ${quantity * current_price:.2f}")
            else:
                print(f"   ⚠️  VALOR BAIXO: ${quantity * current_price:.2f} (pode falhar)")
                
        except Exception as e:
            print(f"   ❌ Erro: {e}")

if __name__ == "__main__":
    check_symbol_minimums_detailed()
    test_order_minimums()