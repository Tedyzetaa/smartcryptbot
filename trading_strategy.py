import pandas as pd
import numpy as np
from datetime import datetime
import time
from config import Config

class AdvancedTradingStrategy:
    def __init__(self):
        self.last_analysis_time = 0
        self.last_signal = 'HOLD'
        self.consecutive_buy_signals = 0
        self.market_trend = "NEUTRAL"

    def calculate_indicators(self, klines_data, timeframe='1m'):
        """Calcula indicadores - CORRIGIDO para 12 colunas"""
        if len(klines_data) < 50:
            print(f"⚠️  Dados insuficientes: {len(klines_data)} candles")
            return None

        try:
            # 🎯 CORREÇÃO: A API da Binance retorna 12 colunas
            # Vamos criar o DataFrame com todas as 12 colunas
            df = pd.DataFrame(klines_data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # 🎯 Manter apenas as colunas que vamos usar
            df = df[['open', 'high', 'low', 'close', 'volume']]
            
            # Converter para float
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            # Remover NaN
            df = df.dropna()

            if len(df) < 30:
                print(f"⚠️  Após limpeza: {len(df)} candles (mínimo: 30)")
                return None

            print(f"✅ DataFrame criado com {len(df)} candles")

            # 🎯 SMAS COMPLETAS PARA GRÁFICO
            df['sma_5'] = df['close'].rolling(window=5).mean()
            df['sma_10'] = df['close'].rolling(window=10).mean()
            df['sma_20'] = df['close'].rolling(window=20).mean()
            df['sma_50'] = df['close'].rolling(window=50).mean()
            
            # 🎯 EMAs
            df['ema_9'] = df['close'].ewm(span=9, adjust=False).mean()
            df['ema_21'] = df['close'].ewm(span=21, adjust=False).mean()
            
            # 🎯 RSI
            df['rsi_14'] = self.calculate_rsi_manual(df['close'], 14)
            
            # 🎯 Volume
            df['volume_sma_20'] = df['volume'].rolling(window=20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_sma_20']
            df['volume_ratio'] = df['volume_ratio'].replace([np.inf, -np.inf], 1.0)
            
            # 🎯 Momentum
            df['momentum_5'] = df['close'].pct_change(periods=5)
            df['momentum_10'] = df['close'].pct_change(periods=10)
            
            # 🎯 Suporte e resistência
            df['support_20'] = df['low'].rolling(window=20).min()
            df['resistance_20'] = df['high'].rolling(window=20).max()
            
            # 🎯 Volatilidade
            df['volatility'] = (df['high'] - df['low']) / df['low'] * 100
            df['volatility'] = df['volatility'].replace([np.inf, -np.inf], 0)
            
            # 🎯 Preenchimento de valores NaN
            df = df.fillna(method='ffill').fillna(method='bfill')
            
            print(f"✅ Indicadores calculados com sucesso")
            return df

        except Exception as e:
            print(f"❌ Erro ao calcular indicadores: {e}")
            import traceback
            traceback.print_exc()
            return None

    def calculate_rsi_manual(self, prices, period=14):
        """Calcula RSI manualmente"""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi.fillna(50)
        except:
            return pd.Series([50] * len(prices), index=prices.index)

    def calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """Calcula MACD"""
        try:
            exp1 = prices.ewm(span=fast, adjust=False).mean()
            exp2 = prices.ewm(span=slow, adjust=False).mean()
            macd = exp1 - exp2
            macd_signal = macd.ewm(span=signal, adjust=False).mean()
            macd_hist = macd - macd_signal
            return macd, macd_signal, macd_hist
        except:
            zeros = pd.Series([0] * len(prices), index=prices.index)
            return zeros, zeros, zeros

    def calculate_bollinger_bands(self, prices, period=20, std_dev=2):
        """Calcula Bollinger Bands"""
        try:
            sma = prices.rolling(period).mean()
            std = prices.rolling(period).std()
            upper_band = sma + (std * std_dev)
            lower_band = sma - (std * std_dev)
            return upper_band, sma, lower_band
        except:
            return prices, prices, prices

    def analyze_market_structure(self, df):
        """Analisa estrutura de mercado"""
        try:
            if df is None or len(df) < 20:
                print("⚠️  Dados insuficientes para análise de estrutura")
                return None
            
            current = df.iloc[-1]
            current_price = current['close']
            
            # Identificar suportes (mínimos locais)
            support_levels = []
            lows = df['low'].values
            
            # Usar janela menor para mercados voláteis
            window = min(8, len(lows) // 3)
            
            for i in range(window, len(lows) - window):
                if lows[i] == min(lows[i-window:i+window]):
                    support_levels.append(lows[i])
            
            # Identificar resistências (máximos locais)
            resistance_levels = []
            highs = df['high'].values
            
            for i in range(window, len(highs) - window):
                if highs[i] == max(highs[i-window:i+window]):
                    resistance_levels.append(highs[i])
            
            # Encontrar mais próximos
            supports_below = [s for s in support_levels if s < current_price]
            resistances_above = [r for r in resistance_levels if r > current_price]
            
            nearest_support = max(supports_below) if supports_below else current_price * 0.95
            nearest_resistance = min(resistances_above) if resistances_above else current_price * 1.05
            
            # Dip detection
            recent_high = df['high'].tail(15).max()
            dip_percent = ((recent_high - current_price) / recent_high) * 100 if recent_high > 0 else 0
            
            # Distâncias
            support_distance = ((current_price - nearest_support) / current_price) * 100 if nearest_support > 0 else 100
            resistance_distance = ((nearest_resistance - current_price) / current_price) * 100 if nearest_resistance > 0 else 100
            
            # Risk/Reward
            risk = max(0.000001, current_price - nearest_support)  # Evitar divisão por zero
            reward = max(0.000001, nearest_resistance - current_price)
            risk_reward = reward / risk
            
            return {
                'current_price': current_price,
                'dip_percent': dip_percent,
                'is_dip': dip_percent >= Config.DOGE_MIN_DIP,
                'nearest_support': nearest_support,
                'nearest_resistance': nearest_resistance,
                'support_distance_pct': support_distance,
                'resistance_distance_pct': resistance_distance,
                'risk_reward_ratio': risk_reward,
                'near_support': support_distance <= Config.DOGE_SUPPORT_DISTANCE,
                'recent_high': recent_high,
                'recent_low': df['low'].tail(15).min()
            }
            
        except Exception as e:
            print(f"❌ Erro na análise de estrutura: {e}")
            return None

    def generate_volatile_signal(self, df, symbol):
        """Sinal otimizado para mercados voláteis"""
        try:
            if df is None or len(df) < 20:
                return 'HOLD'
            
            current = df.iloc[-1]
            
            market_structure = self.analyze_market_structure(df)
            if not market_structure:
                return 'HOLD'
            
            current_price = current['close']
            score = 0
            buy_signals = 0
            conditions_met = []
            
            # 1. DIP DETECTION (35%)
            if market_structure['is_dip']:
                dip_strength = min(market_structure['dip_percent'], 15)
                score += 0.20
                score += (dip_strength / 15) * 0.15
                buy_signals += 1
                conditions_met.append(f"DIP_{dip_strength:.1f}%")
            
            # 2. SUPORTE PRÓXIMO (25%)
            if market_structure['near_support']:
                score += 0.15
                buy_signals += 1
                conditions_met.append("NEAR_SUPPORT")
            
            support_distance = market_structure['support_distance_pct']
            if support_distance <= 1.0:
                score += 0.10
                conditions_met.append("VERY_CLOSE_SUPPORT")
            
            # 3. MOMENTUM POSITIVO (20%)
            momentum_5 = current.get('momentum_5', 0)
            momentum_10 = current.get('momentum_10', 0)
            
            if not pd.isna(momentum_5) and not pd.isna(momentum_10):
                if momentum_5 > 0 and momentum_10 > 0:
                    score += 0.10
                    buy_signals += 1
                    conditions_met.append("POSITIVE_MOMENTUM")
            
            rsi = current.get('rsi_14', 50)
            if not pd.isna(rsi) and rsi < 40:
                score += 0.05
                conditions_met.append("RSI_OVERSOLD")
            
            volume_ratio = current.get('volume_ratio', 1)
            if not pd.isna(volume_ratio) and volume_ratio > 1.5:
                score += 0.05
                buy_signals += 1
                conditions_met.append("HIGH_VOLUME")
            
            # 4. ALINHAMENTO DE MÉDIAS (10%)
            sma_5 = current.get('sma_5', 0)
            sma_20 = current.get('sma_20', 0)
            sma_50 = current.get('sma_50', 0)
            
            if (not pd.isna(sma_5) and not pd.isna(sma_20) and not pd.isna(sma_50) and
                sma_5 > sma_20 and sma_20 > sma_50):
                score += 0.10
                buy_signals += 1
                conditions_met.append("BULLISH_ALIGNMENT")
            
            # 5. RISK/REWARD (10%)
            risk_reward = market_structure['risk_reward_ratio']
            if risk_reward >= 2.0:
                score += 0.10
                buy_signals += 1
                conditions_met.append("GOOD_RR")
            elif risk_reward >= 1.5:
                score += 0.05
                conditions_met.append("OK_RR")
            
            # 🎯 BÔNUS POR CONFIRMAÇÕES MÚLTIPLAS
            if buy_signals >= 4:
                score = min(1.0, score * 1.2)
                conditions_met.append("STRONG_CONFIRMATION")
            elif buy_signals >= 3:
                score = min(1.0, score * 1.1)
                conditions_met.append("GOOD_CONFIRMATION")
            
            # 🎯 DECISÃO
            current_time = time.time()
            
            if (score >= Config.ENTRY_SCORE_THRESHOLD and 
                buy_signals >= Config.MIN_CONFIRMATIONS and
                (current_time - self.last_analysis_time > 5 or self.last_signal != 'BUY')):
                
                self.last_analysis_time = current_time
                self.last_signal = 'BUY'
                
                print(f"\n🎯 SINAL DE COMPRA DETECTADO:")
                print(f"   📊 Score: {score:.2f}")
                print(f"   📈 Sinais: {buy_signals}")
                print(f"   📉 Dip: {market_structure['dip_percent']:.1f}%")
                print(f"   🛡️  Dist. Suporte: {support_distance:.2f}%")
                print(f"   ⚖️  R/R: {risk_reward:.1f}")
                if len(conditions_met) > 0:
                    print(f"   ⚡ Condições: {', '.join(conditions_met[:5])}")
                
                return 'BUY'
            
            # 🎯 SINAL DE VENDA (apenas se sobrecomprado)
            sell_conditions = []
            if not pd.isna(rsi) and rsi > 70:
                sell_conditions.append("RSI_OVERBOUGHT")
            
            if (not pd.isna(volume_ratio) and volume_ratio > 2.0 and 
                not pd.isna(sma_5) and current_price < sma_5):
                sell_conditions.append("HIGH_VOL_DECLINE")
            
            if len(sell_conditions) >= 2:
                self.last_signal = 'SELL'
                return 'SELL'
            
            return 'HOLD'
                
        except Exception as e:
            print(f"❌ Erro no sinal volátil: {e}")
            import traceback
            traceback.print_exc()
            return 'HOLD'

    def find_best_symbol_enhanced(self, symbols, client):
        """Busca por oportunidades voláteis - CORRIGIDO"""
        symbol = 'DOGEUSDT'
        analysis_results = {}
        
        current_time = time.time()
        if current_time - self.last_analysis_time < 2:  # Limitar frequência
            return None, analysis_results
        
        try:
            print(f"\n🔍 Analisando {symbol} para oportunidades voláteis...")
            
            # Usar timeframe de 1m para análise mais rápida
            klines = client.get_klines(symbol, '1m', 100)
            if not klines or len(klines) < 50:
                print(f"❌ Dados insuficientes para {symbol}: {len(klines) if klines else 0} candles")
                return None, {}
            
            print(f"✅ {len(klines)} candles obtidos")
            
            df = self.calculate_indicators(klines, '1m')
            if df is None or len(df) < 30:
                print(f"❌ DataFrame inválido para {symbol}")
                return None, {}
            
            signal = self.generate_volatile_signal(df, symbol)
            market_structure = self.analyze_market_structure(df)
            
            if not market_structure:
                print(f"❌ Não foi possível analisar estrutura de {symbol}")
                return None, {}
            
            current = df.iloc[-1]
            current_price = current['close']
            
            # 🎯 CALCULAR SCORE DE OPORTUNIDADE
            opportunity_score = 0
            
            if market_structure['is_dip']:
                dip_strength = min(market_structure['dip_percent'], 15)
                opportunity_score += (dip_strength / 15) * 0.4
            
            if market_structure['near_support']:
                opportunity_score += 0.3
            
            volume_ratio = current.get('volume_ratio', 1)
            if not pd.isna(volume_ratio) and volume_ratio > 1.5:
                opportunity_score += 0.15
            
            if market_structure['risk_reward_ratio'] >= 1.5:
                opportunity_score += 0.15
            
            # 🎯 SALVAR ANÁLISE
            analysis_results[symbol] = {
                'score': opportunity_score,
                'signal': signal,
                'price': current_price,
                'market_structure': market_structure,
                'rsi': current['rsi_14'] if 'rsi_14' in current and not pd.isna(current['rsi_14']) else 50,
                'volume_ratio': volume_ratio if not pd.isna(volume_ratio) else 1.0,
                'momentum_5': current.get('momentum_5', 0),
                'momentum_10': current.get('momentum_10', 0),
                'sma_5': current['sma_5'] if 'sma_5' in current and not pd.isna(current['sma_5']) else current_price,
                'sma_20': current['sma_20'] if 'sma_20' in current and not pd.isna(current['sma_20']) else current_price,
                'sma_50': current['sma_50'] if 'sma_50' in current and not pd.isna(current['sma_50']) else current_price,
                'dip_strength': market_structure['dip_percent'],
                'support_distance': market_structure['support_distance_pct'],
                'risk_reward': market_structure['risk_reward_ratio'],
                'timeframe': '1m',
                'is_favorable_entry': opportunity_score >= Config.ENTRY_SCORE_THRESHOLD and signal == 'BUY'
            }
            
            # 🎯 LOG DETALHADO
            print(f"\n📊 {symbol} ANÁLISE:")
            print(f"   💰 Preço: ${current_price:.6f}")
            print(f"   📉 Dip: {market_structure['dip_percent']:.1f}%")
            print(f"   🛡️  Dist. Suporte: {market_structure['support_distance_pct']:.2f}%")
            print(f"   ⚖️  R/R: {market_structure['risk_reward_ratio']:.1f}")
            
            sma_20_val = current['sma_20'] if 'sma_20' in current and not pd.isna(current['sma_20']) else None
            if sma_20_val:
                print(f"   📊 SMA20: ${sma_20_val:.6f}")
            
            print(f"   🔊 Volume: {volume_ratio:.1f}x")
            print(f"   📈 Momentum 5: {current.get('momentum_5', 0)*100:.2f}%")
            print(f"   🎯 Score: {opportunity_score:.2f}")
            print(f"   📡 Sinal: {signal}")
            print(f"   🕒 Hora: {datetime.now().strftime('%H:%M:%S')}")
            
            if signal == 'BUY' and opportunity_score >= Config.ENTRY_SCORE_THRESHOLD:
                print(f"\n⭐ OPORTUNIDADE VOLÁTIL DETECTADA! Score: {opportunity_score:.2f}")
                return symbol, analysis_results
            
        except Exception as e:
            print(f"❌ Erro analisando {symbol}: {str(e)}")
            import traceback
            traceback.print_exc()
        
        return None, analysis_results