import time
import pandas as pd
from datetime import datetime
from binance_client import BinanceClient
from trading_strategy import AdvancedTradingStrategy
from config import Config

class SmartTradingBot:
    def __init__(self):
        self.client = BinanceClient()
        self.strategy = AdvancedTradingStrategy()
        self.current_symbol = None
        self.position_opened = False
        self.entry_price = 0
        self.position_size = 0
        self.trade_history = []
        self.analysis_results = {}
        self.production_mode = not Config.TESTNET_MODE
        self.auto_trading = False
        self.total_fees = 0.0
        self.total_trades = 0
        self.profitable_trades = 0
        self.last_monitor_time = datetime.now()
        self.partial_taken = False
        self.best_entry_price = 0
        self.position_opened_time = None
        self.consecutive_losses = 0

        # 🎯 LOG DE CONFIGURAÇÃO
        print("=" * 60)
        print("🚀 SMART CRYPTO BOT - MODO VOLÁTIL")
        print("=" * 60)
        print(f"💸 Capital: ${Config.INITIAL_CAPITAL:.2f}")
        print(f"🎯 Take Profit: {Config.BASE_TAKE_PROFIT*100:.2f}%")
        print(f"🛑 Stop Loss: {Config.BASE_STOP_LOSS*100:.2f}%")
        print(f"📊 Taxas: {Config.TAKER_FEE*100:.1f}%")
        print(f"🎯 Score Mínimo: {Config.ENTRY_SCORE_THRESHOLD:.2f}")
        print(f"🔢 Confirmações: {Config.MIN_CONFIRMATIONS}")
        print(f"⏱️  Verificação: {Config.UPDATE_INTERVAL}ms")
        print(f"📈 Símbolo: {Config.SYMBOLS_TO_MONITOR[0]}")
        print(f"🔧 Modo: {'TESTNET' if not self.production_mode else 'PRODUÇÃO'}")
        print(f"💰 POSIÇÃO: 100% DO SALDO DISPONÍVEL")
        print(f"🚨 BOTÃO DE EMERGÊNCIA ATIVADO")
        print("=" * 60)

    def emergency_sell_all(self):
        """🚨 VENDA DE EMERGÊNCIA - Fecha posição imediatamente"""
        try:
            if not self.position_opened or not self.current_symbol:
                print("🚨 Nenhuma posição aberta para venda de emergência")
                return False
            
            print("\n" + "="*60)
            print("🚨🚨🚨 VENDA DE EMERGÊNCIA ACIONADA 🚨🚨🚨")
            print("="*60)
            print(f"🔴 FECHANDO POSIÇÃO IMEDIATAMENTE!")
            print(f"📊 Símbolo: {self.current_symbol}")
            print(f"📈 Quantidade: {self.position_size}")
            print(f"💰 Preço de entrada: ${self.entry_price:.6f}")
            print("="*60)
            
            # Obter preço atual para cálculo
            price_info = self.client.get_symbol_price(self.current_symbol)
            if not price_info or 'price' not in price_info:
                print("❌ Não foi possível obter preço atual, tentando venda a mercado...")
                current_price = self.entry_price * 0.995  # Assume 0.5% abaixo para venda rápida
            else:
                current_price = float(price_info['price'])
            
            # Executar venda de emergência
            result = self.client.place_market_order(
                self.current_symbol, 'SELL', self.position_size
            )
            
            if result and 'orderId' in result:
                # Cálculos
                entry_value = self.entry_price * self.position_size
                current_value = current_price * self.position_size
                
                buy_fee = entry_value * Config.TAKER_FEE
                sell_fee = current_value * Config.TAKER_FEE
                
                gross_pnl = current_value - entry_value
                net_pnl = gross_pnl - buy_fee - sell_fee
                
                gross_pnl_percent = (gross_pnl / entry_value) * 100 if entry_value != 0 else 0
                net_pnl_percent = (net_pnl / entry_value) * 100 if entry_value != 0 else 0
                
                time_in_position = (datetime.now() - self.position_opened_time).total_seconds() if self.position_opened_time else 0
                
                print(f"\n✅ VENDA DE EMERGÊNCIA EXECUTADA!")
                print(f"   📊 {self.position_size} DOGE vendidos")
                print(f"   💰 Preço de venda: ${current_price:.6f}")
                print(f"   📈 P&L Bruto: {gross_pnl_percent:+.2f}% (${gross_pnl:+.4f})")
                print(f"   💸 P&L Líquido: {net_pnl_percent:+.2f}% (${net_pnl:+.4f})")
                print(f"   ⏱️  Tempo na posição: {int(time_in_position)}s")
                print(f"   📊 ID da ordem: {result['orderId']}")
                print(f"   🚨 MOTIVO: VENDA DE EMERGÊNCIA MANUAL")
                
                # Salvar no histórico
                trade_record = {
                    'timestamp': datetime.now(),
                    'symbol': self.current_symbol,
                    'action': 'SELL',
                    'price': current_price,
                    'quantity': self.position_size,
                    'gross_pnl': gross_pnl,
                    'net_pnl': net_pnl,
                    'fees': buy_fee + sell_fee,
                    'gross_pnl_percent': gross_pnl_percent,
                    'net_pnl_percent': net_pnl_percent,
                    'time_in_position': time_in_position,
                    'reason': 'EMERGENCY_SELL_MANUAL',
                    'production': self.production_mode,
                    'emergency': True
                }
                self.trade_history.append(trade_record)
                
                # Atualizar estatísticas
                self.total_trades += 1
                self.total_fees += (buy_fee + sell_fee)
                if net_pnl > 0:
                    self.profitable_trades += 1
                    self.consecutive_losses = 0
                else:
                    self.consecutive_losses += 1
                
                # Resetar posição
                self.position_opened = False
                self.current_symbol = None
                self.entry_price = 0
                self.position_size = 0
                self.position_opened_time = None
                self.partial_taken = False
                
                # Mostrar resumo
                self.print_trade_summary()
                
                # 🔴 ALERTA SONORO (no console)
                print("\a")  # Beep do sistema
                print("🔔 VENDA DE EMERGÊNCIA CONCLUÍDA COM SUCESSO!")
                
                return True
                
            else:
                print("❌ FALHA NA VENDA DE EMERGÊNCIA!")
                print("🔄 Tentando novamente...")
                
                # Tentativa alternativa
                time.sleep(0.5)
                result2 = self.client.place_market_order(
                    self.current_symbol, 'SELL', self.position_size
                )
                
                if result2:
                    print("✅ Venda de emergência executada na segunda tentativa")
                    # Resetar posição mesmo sem cálculos detalhados
                    self.position_opened = False
                    self.current_symbol = None
                    self.entry_price = 0
                    self.position_size = 0
                    return True
                else:
                    print("💥 FALHA CRÍTICA NA VENDA DE EMERGÊNCIA")
                    return False
                    
        except Exception as e:
            print(f"💥 ERRO NA VENDA DE EMERGÊNCIA: {e}")
            import traceback
            traceback.print_exc()
            return False

    def set_auto_trading(self, enabled):
        self.auto_trading = enabled
        status = "ATIVADO" if enabled else "DESATIVADO"
        print(f"🔧 Trading Automático: {status}")

    def execute_trading_decision(self):
        try:
            # 🚨 PRIORIDADE: Monitorar posição aberta
            if self.position_opened:
                self.monitor_current_position()
                return  # Não analisa novas entradas enquanto tem posição

            if not self.auto_trading:
                return

            # Análise de mercado
            best_symbol, analysis = self.strategy.find_best_symbol_enhanced(
                Config.SYMBOLS_TO_MONITOR, self.client
            )
            
            if not best_symbol:
                return

            best_analysis = analysis[best_symbol]
            usdt_balance = self.client.get_usdt_balance()

            if usdt_balance < Config.MIN_TRADING_AMOUNT:
                print(f"💰 Saldo insuficiente: ${usdt_balance:.2f}")
                return

            # 🎯 CONDIÇÕES DE ENTRADA VOLÁTEIS
            if (not self.position_opened and 
                best_analysis['signal'] == 'BUY' and 
                best_analysis['is_favorable_entry']):
                
                if usdt_balance >= Config.MIN_TRADING_AMOUNT:
                    print(f"\n⚡ CONDIÇÕES ATENDIDAS PARA ENTRADA VOLÁTIL!")
                    self.open_position(best_symbol, usdt_balance, best_analysis)

        except Exception as e:
            print(f"❌ Erro na execução: {e}")
            import traceback
            traceback.print_exc()

    def open_position(self, symbol, usdt_balance, analysis):
        try:
            if symbol != 'DOGEUSDT':
                return

            price_info = self.client.get_symbol_price(symbol)
            if not price_info or 'price' not in price_info:
                print("❌ Não foi possível obter preço atual")
                return
                
            current_price = float(price_info['price'])

            # 🎯 CÁLCULO DE VOLATILIDADE PARA POSIÇÃO
            klines = self.client.get_klines(symbol, '1m', 10)
            volatility = 2.0
            
            if klines and len(klines) >= 5:
                try:
                    df = pd.DataFrame(klines, columns=[
                        'timestamp', 'open', 'high', 'low', 'close', 'volume',
                        'close_time', 'quote_asset_volume', 'number_of_trades',
                        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
                    ])
                    
                    df = df[['open', 'high', 'low', 'close']]
                    
                    for col in ['open', 'high', 'low', 'close']:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    
                    ranges = (df['high'] - df['low']) / df['low']
                    volatility = ranges.mean() * 100
                except Exception as e:
                    print(f"⚠️  Erro ao calcular volatilidade: {e}")
                    volatility = 2.0

            # 🎯 AGORA USA 100% DO SALDO (Config.MAX_POSITION_PERCENT = 1.0)
            position_percent = Config.MAX_POSITION_PERCENT  # 100%
            
            # Apenas reduz em caso de volatilidade EXTREMA
            if volatility > 8.0:
                position_percent = 0.8  # 80% em volatilidade extrema
                print(f"⚠️  VOLATILIDADE EXTREMA ({volatility:.1f}%), usando 80% do saldo")
            elif volatility > 5.0:
                position_percent = 0.9  # 90% em alta volatilidade
                print(f"⚠️  Alta volatilidade ({volatility:.1f}%), usando 90% do saldo")
            
            # 🔴 USAR TODO O SALDO DISPONÍVEL (100% por padrão)
            investment = usdt_balance * position_percent
            
            # Subtrair uma pequena margem para taxas e spread
            investment = investment * 0.995  # 0.5% de margem de segurança
            
            # Calcular quantidade de DOGE (inteira)
            quantity = int(investment / current_price)
            
            if quantity < Config.DOGE_MIN_QTY:
                print(f"❌ Quantidade insuficiente: {quantity} < {Config.DOGE_MIN_QTY}")
                return

            actual_investment = quantity * current_price
            
            print(f"\n⚡ ENTRADA VOLÁTIL (100% DO SALDO):")
            print(f"   📊 Símbolo: {symbol}")
            print(f"   💰 Preço: ${current_price:.6f}")
            print(f"   💸 Saldo USDT: ${usdt_balance:.4f}")
            print(f"   📈 Quantidade: {quantity} DOGE")
            print(f"   💰 Investimento: ${actual_investment:.4f}")
            print(f"   📊 % do Saldo: {position_percent*100:.0f}%")
            print(f"   ⚡ Volatilidade: {volatility:.1f}%")
            print(f"   🎯 Score da análise: {analysis['score']:.2f}")
            print(f"   💰 Valor por DOGE: ${current_price:.6f}")

            result = self.client.place_market_order(symbol, 'BUY', quantity)
            
            if result and 'orderId' in result:
                self.position_opened = True
                self.current_symbol = symbol
                self.entry_price = current_price
                self.best_entry_price = current_price
                self.position_size = quantity
                self.position_opened_time = datetime.now()
                self.partial_taken = False
                
                buy_fee = actual_investment * Config.TAKER_FEE
                self.total_fees += buy_fee
                
                trade_record = {
                    'timestamp': datetime.now(),
                    'symbol': symbol,
                    'action': 'BUY',
                    'price': current_price,
                    'quantity': quantity,
                    'investment': actual_investment,
                    'fees': buy_fee,
                    'volatility': volatility,
                    'score': analysis['score'],
                    'dip_strength': analysis['dip_strength'],
                    'reason': 'FULL_BALANCE_ENTRY',
                    'production': self.production_mode
                }
                self.trade_history.append(trade_record)
                
                print(f"\n✅ COMPRA EXECUTADA COM 100% DO SALDO!")
                print(f"   🎯 {quantity:.0f} DOGE @ ${current_price:.6f}")
                print(f"   💰 Total: ${actual_investment:.4f}")
                print(f"   📊 ID: {result['orderId']}")
                print(f"   🕒 Hora: {datetime.now().strftime('%H:%M:%S')}")
                print(f"   💸 Taxa estimada: ${buy_fee:.4f}")
                
            else:
                print("❌ FALHA NA EXECUÇÃO DA ORDEM")
                
        except Exception as e:
            print(f"❌ Erro ao comprar: {e}")
            import traceback
            traceback.print_exc()

    def monitor_current_position(self):
        try:
            if not self.position_opened or not self.current_symbol:
                return

            price_info = self.client.get_symbol_price(self.current_symbol)
            if not price_info or 'price' not in price_info:
                return
                
            current_price = float(price_info['price'])
            
            # 🎯 PARÂMETROS DINÂMICOS
            klines = self.client.get_klines(self.current_symbol, '1m', 10)
            volatility = 2.0
            
            if klines and len(klines) >= 5:
                try:
                    df = pd.DataFrame(klines, columns=[
                        'timestamp', 'open', 'high', 'low', 'close', 'volume',
                        'close_time', 'quote_asset_volume', 'number_of_trades',
                        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
                    ])
                    
                    df = df[['open', 'high', 'low', 'close']]
                    
                    for col in ['open', 'high', 'low', 'close']:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    
                    ranges = (df['high'] - df['low']) / df['low']
                    volatility = ranges.mean() * 100
                except:
                    volatility = 2.0
            
            # 🎯 AJUSTE DINÂMICO DE TP/SL
            dynamic_tp = Config.DOGE_TAKE_PROFIT
            dynamic_sl = Config.DOGE_STOP_LOSS
            
            if volatility > 5.0:
                dynamic_tp *= 1.3
                dynamic_sl *= 1.2
            elif volatility > 3.0:
                dynamic_tp *= 1.15
                dynamic_sl *= 1.1
            
            take_profit_price = self.entry_price * (1 + dynamic_tp)
            stop_loss_price = self.entry_price * (1 - dynamic_sl)
            
            # 🎯 CÁLCULO P&L
            pnl_percent = ((current_price - self.entry_price) / self.entry_price) * 100
            pnl_value = (current_price - self.entry_price) * self.position_size
            
            # Log a cada 10 segundos
            current_time = datetime.now()
            if (current_time - self.last_monitor_time).total_seconds() >= 10:
                self.last_monitor_time = current_time
                
                print(f"\n🔍 MONITORAMENTO (100% POSIÇÃO):")
                print(f"   💰 Entrada: ${self.entry_price:.6f}")
                print(f"   📈 Atual: ${current_price:.6f} ({pnl_percent:+.2f}%)")
                print(f"   💸 Valor P&L: ${pnl_value:+.4f}")
                print(f"   🎯 TP: ${take_profit_price:.6f} (+{dynamic_tp*100:.2f}%)")
                print(f"   🛑 SL: ${stop_loss_price:.6f} (-{dynamic_sl*100:.2f}%)")
                print(f"   ⚡ Volatilidade: {volatility:.1f}%")
                print(f"   📊 Posição: {self.position_size} DOGE")
                print(f"   💰 Valor Posição: ${current_price * self.position_size:.4f}")
                print(f"   🕒 Tempo: {(current_time - self.position_opened_time).seconds}s")
            
            # 🎯 STOP LOSS
            if current_price <= stop_loss_price:
                print(f"\n🛑 STOP LOSS ATIVADO! Preço: ${current_price:.6f}")
                print(f"   💸 Perda: {pnl_percent:.2f}% (${pnl_value:.4f})")
                self.close_position("SL_VOLATILIDADE", current_price)
                return
                
            # 🎯 TAKE PROFIT
            if current_price >= take_profit_price:
                print(f"\n🎯 TAKE PROFIT ATIVADO! Preço: ${current_price:.6f}")
                print(f"   💰 Lucro: {pnl_percent:.2f}% (${pnl_value:.4f})")
                self.close_position("TP_VOLATILIDADE", current_price)
                return

        except Exception as e:
            print(f"❌ Erro no monitoramento: {e}")

    def close_position(self, reason, current_price):
        try:
            print(f"\n🎯 FECHANDO POSIÇÃO: {reason}")
            
            result = self.client.place_market_order(
                self.current_symbol, 'SELL', self.position_size
            )
            
            if result and 'orderId' in result:
                entry_value = self.entry_price * self.position_size
                current_value = current_price * self.position_size
                
                buy_fee = entry_value * Config.TAKER_FEE
                sell_fee = current_value * Config.TAKER_FEE
                
                gross_pnl = current_value - entry_value
                net_pnl = gross_pnl - buy_fee - sell_fee
                
                gross_pnl_percent = (gross_pnl / entry_value) * 100 if entry_value != 0 else 0
                net_pnl_percent = (net_pnl / entry_value) * 100 if entry_value != 0 else 0
                
                closed_symbol = self.current_symbol
                closed_quantity = self.position_size
                time_in_position = (datetime.now() - self.position_opened_time).total_seconds() if self.position_opened_time else 0

                print(f"\n✅ VENDA CONCLUÍDA:")
                print(f"   📊 {closed_quantity} DOGE")
                print(f"   💰 Preço: ${current_price:.6f}")
                print(f"   📈 P&L Bruto: {gross_pnl_percent:+.2f}% (${gross_pnl:+.4f})")
                print(f"   💸 P&L Líquido: {net_pnl_percent:+.2f}% (${net_pnl:+.4f})")
                print(f"   💰 Taxas: ${buy_fee + sell_fee:.4f}")
                print(f"   ⏱️  Tempo: {int(time_in_position)}s")
                print(f"   📊 Razão: {reason}")
                
                # Reset
                self.position_opened = False
                self.current_symbol = None
                self.entry_price = 0
                self.position_size = 0
                self.position_opened_time = None
                
                # Estatísticas
                self.total_trades += 1
                self.total_fees += (buy_fee + sell_fee)
                if net_pnl > 0:
                    self.profitable_trades += 1
                    self.consecutive_losses = 0
                else:
                    self.consecutive_losses += 1
                
                # Histórico
                trade_record = {
                    'timestamp': datetime.now(),
                    'symbol': closed_symbol,
                    'action': 'SELL',
                    'price': current_price,
                    'quantity': closed_quantity,
                    'gross_pnl': gross_pnl,
                    'net_pnl': net_pnl,
                    'fees': buy_fee + sell_fee,
                    'gross_pnl_percent': gross_pnl_percent,
                    'net_pnl_percent': net_pnl_percent,
                    'time_in_position': time_in_position,
                    'reason': reason,
                    'production': self.production_mode
                }
                self.trade_history.append(trade_record)
                
                # 🎯 RESUMO
                self.print_trade_summary()
                
            else:
                print("❌ FALHA: Venda não executada")
                
        except Exception as e:
            print(f"❌ ERRO na venda: {e}")
            import traceback
            traceback.print_exc()

    def print_trade_summary(self):
        closed_trades = [t for t in self.trade_history if t['action'] == 'SELL']
        
        if not closed_trades:
            return
        
        total_trades = len(closed_trades)
        profitable_trades = len([t for t in closed_trades if t.get('net_pnl', 0) > 0])
        
        total_net_pnl = sum(t.get('net_pnl', 0) for t in closed_trades)
        
        win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
        
        print(f"\n📊 RESUMO DE TRADES:")
        print(f"   📈 Total Trades: {total_trades}")
        print(f"   ✅ Lucrativos: {profitable_trades}")
        print(f"   📊 Win Rate: {win_rate:.1f}%")
        print(f"   💰 Lucro Total: ${total_net_pnl:+.4f}")
        if self.consecutive_losses > 0:
            print(f"   ⚠️  Perdas consecutivas: {self.consecutive_losses}")
        print("=" * 40)

    def get_portfolio_info(self):
        try:
            usdt_balance = self.client.get_usdt_balance()
            
            doge_balance = 0.0
            account_info = self.client.get_account_info()
            if account_info and 'balances' in account_info:
                for balance in account_info['balances']:
                    if balance['asset'] == 'DOGE':
                        doge_balance = float(balance['free'])
                        break
            
            closed_trades = [t for t in self.trade_history if t['action'] == 'SELL']
            total_trades = len(closed_trades)
            profitable_trades = len([t for t in closed_trades if t.get('net_pnl', 0) > 0])
            
            total_net_pnl = sum(t.get('net_pnl', 0) for t in closed_trades)
            total_fees = sum(t.get('fees', 0) for t in self.trade_history)
            
            win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
            
            current_pnl_percent = 0
            if self.position_opened and self.current_symbol:
                price_info = self.client.get_symbol_price(self.current_symbol)
                if price_info and 'price' in price_info:
                    current_price = float(price_info['price'])
                    current_pnl_percent = ((current_price - self.entry_price) / self.entry_price) * 100
            
            return {
                'usdt_balance': usdt_balance,
                'doge_balance': doge_balance,
                'position_opened': self.position_opened,
                'current_symbol': self.current_symbol,
                'entry_price': self.entry_price,
                'position_size': self.position_size,
                'current_pnl_percent': current_pnl_percent,
                'total_trades': total_trades,
                'profitable_trades': profitable_trades,
                'win_rate': win_rate,
                'total_net_pnl': total_net_pnl,
                'total_fees': total_fees,
                'production_mode': self.production_mode,
                'auto_trading': self.auto_trading
            }
        except:
            return {
                'usdt_balance': 0,
                'doge_balance': 0,
                'position_opened': False,
                'current_symbol': None,
                'entry_price': 0,
                'position_size': 0,
                'current_pnl_percent': 0,
                'total_trades': 0,
                'profitable_trades': 0,
                'win_rate': 0,
                'total_net_pnl': 0,
                'total_fees': 0,
                'production_mode': self.production_mode,
                'auto_trading': self.auto_trading
            }