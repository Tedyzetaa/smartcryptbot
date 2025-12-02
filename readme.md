🤖 Smart Crypto Bot - DOGEUSDT
<div align="center">
https://img.shields.io/badge/Python-3.8%252B-blue
https://img.shields.io/badge/Binance-API-orange
https://img.shields.io/badge/Automated-Trading-green
https://img.shields.io/badge/License-MIT-yellow

Bot de trading automatizado focado em DOGEUSDT com análise técnica avançada

Características • Instalação • Configuração • Estratégia • Interface • Contribuição

</div>
📋 Índice
📊 Visão Geral

✨ Características

⚙️ Instalação

🔧 Configuração

🎯 Estratégia de Trading

📈 Análise Técnica

💻 Interface Gráfica

⚠️ Gerenciamento de Risco

📊 Estrutura do Projeto

🚀 Uso

🔍 Logs e Monitoramento

🤝 Contribuição

📄 Licença

📊 Visão Geral
O Smart Crypto Bot é um sistema de trading automatizado desenvolvido em Python que opera exclusivamente com DOGEUSDT na exchange Binance. O bot utiliza análise técnica avançada, múltiplas médias móveis e detecção de "dips" (retrações de preço) para identificar oportunidades de compra em níveis de suporte, maximizando a relação risco/recompensa.

⚠️ AVISO: Este bot opera com dinheiro real quando configurado em modo produção. Use por sua conta e risco.

✨ Características
🎯 Foco Exclusivo DOGEUSDT
Análise profunda e especializada em DOGE

Parâmetros otimizados para volatilidade de meme coins

Estratégia específica para características do DOGE

📈 Análise Técnica Avançada
12 Médias Móveis (SMA 5, 10, 20, 30, 50, 75, 100, 150, 200 + EMAs correspondentes)

Indicadores múltiplos: RSI (7, 14, 24), MACD, Bollinger Bands, Estocástico

Análise de volume: OBV, Volume Ratio, VWAP

Identificação automática de suportes e resistências

Detecção de dips (retrações de 3-15%)

🛡️ Gerenciamento de Risco Inteligente
Stop Loss dinâmico (1.5%)

Take Profit otimizado (0.4%)

Relação risco/recompensa mínima 2:1

Verificação contínua em tempo real

Múltiplas camadas de proteção

💻 Interface Moderna
Gráfico de candlestick em tempo real

Painel de portfólio completo (USDT + DOGE)

Histórico de trades da Binance integrado

Console de logs colorido

Modos Testnet e Produção

⚡ Performance
Monitoramento a cada 1 segundo

Análise em timeframe de 5 minutos

Rate limiting inteligente

Sistema de fallback e recuperação

⚙️ Instalação
Requisitos
Python 3.8 ou superior

Conta na Binance (real ou testnet)

Chaves API da Binance

Passo a Passo
Clone o repositório

bash
git clone https://github.com/seu-usuario/smart-crypto-bot.git
cd smart-crypto-bot
Crie um ambiente virtual

bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
Instale as dependências

bash
pip install -r requirements.txt
Configure as chaves API

bash
cp .env.example .env
# Edite o arquivo .env com suas chaves
🔧 Configuração
Arquivo .env
env
# Modo (True para testnet, False para produção)
TESTNET_MODE=True

# Chaves API Binance Testnet
BINANCE_API_KEY=sua_api_key_aqui
BINANCE_SECRET_KEY=sua_secret_key_aqui

# Para produção, use suas chaves reais e TESTNET_MODE=False
Configurações Principais (config.py)
python
# 🎯 CONFIGURAÇÃO DOGEUSDT
INITIAL_CAPITAL = 2.0            # Capital inicial em USDT
MIN_TRADING_AMOUNT = 1.0         # Mínimo para operar
MAX_POSITION_PERCENT = 0.9       # 90% do capital por trade

# 🎯 TAKE PROFIT E STOP LOSS
TAKE_PROFIT_PERCENT = 0.004      # 0.4% (DOGE é volátil)
STOP_LOSS_PERCENT = 0.015        # 1.5% (proteção maior)

# 💰 TAXAS BINANCE
TAKER_FEE = 0.001                # 0.1% por trade

# ⏰ PERFORMANCE
UPDATE_INTERVAL = 1000           # 1 segundo entre verificações

# 🎯 SÍMBOLO ÚNICO
SYMBOLS_TO_MONITOR = ['DOGEUSDT']

# ⏰ TIMEFRAME PARA ANÁLISE
DIP_ANALYSIS_TIMEFRAME = '5m'

# 🐕 PARÂMETROS ESPECÍFICOS DOGE
DOGE_MIN_DIP = 3.0               # Dip mínimo de 3%
DOGE_MAX_DIP = 15.0              # Dip máximo de 15%
DOGE_SUPPORT_DISTANCE = 1.5      # Máximo 1.5% do suporte
DOGE_MIN_QTY = 1.0               # Mínimo 1 DOGE
🎯 Estratégia de Trading
📊 Lógica de Entrada (Compra)
O bot só compra quando todas estas condições são atendidas:

Dip Detectado: Retração de 3% a 15% do high recente

Próximo de Suporte: Máximo 1.5% de distância do suporte mais próximo

Alinhamento Bullish: SMA50 > SMA100 > SMA150

RSI Ideal: Entre 25-40 (sobrevendido mas não extremo)

Volume Confirmado: Volume > 1.5x da média

Risco/Recompensa: Mínimo 2:1

Score Mínimo: 80% no sistema de pontuação

💰 Lógica de Saída
Take Profit: +0.4% no preço (P&L bruto)

Stop Loss: -1.5% no preço

Venda Técnica: Quando análise gera sinal SELL com P&L positivo

Deadline: Monitoramento contínuo a cada 1 segundo

📈 Análise em Múltiplas Camadas
text
1. Análise Estrutural (5min)
   ├── Identificação de suportes/resistências
   ├── Cálculo de risco/recompensa
   └── Detecção de dips

2. Análise Técnica
   ├── 12 médias móveis
   ├── 5 indicadores principais
   └── Análise de volume

3. Pontuação Final
   ├── Sistema de scoring 0-100%
   └── Múltiplas confirmações necessárias
📈 Análise Técnica
Médias Móveis Implementadas
Tipo	Períodos	Função
SMAs	5, 10, 20, 30, 50, 75, 100, 150, 200	Tendência
EMAs	5, 9, 12, 21, 26, 50, 75, 100, 150, 200	Sensibilidade
Análise	Distâncias relativas, alinhamentos	Força da tendência
Indicadores Técnicos
RSI (7, 14, 24 períodos)

MACD (12, 26, 9)

Bollinger Bands (20 e 50 períodos)

Estocástico (14, 3)

OBV (On Balance Volume)

ATR (Average True Range)

VWAP (Volume Weighted Average Price)

ADX (Average Directional Index)

Identificação de Suportes/Resistências
Mínimos/máximos locais (20 períodos)

Níveis Fibonacci (0.382, 0.618)

Médias móveis como suporte dinâmico

Bandas de Bollinger

💻 Interface Gráfica
Painel Esquerdo
text
📊 Portfólio
├── Saldo USDT
├── Saldo DOGE
├── Posição (ABERTA/FECHADA)
├── Preço de Entrada
├── P&L Líquido
├── Win Rate
├── Total Trades
├── Taxas Totais
└── Lucro Total

🎮 Controles
├── Iniciar/Parar Trading
├── Preço máximo compra
├── Risco por trade
├── Limpar Console
└── Atualizar Histórico

📋 Histórico Binance
├── Data/Hora
├── Side (BUY/SELL)
├── Preço
├── Quantidade
├── Total
├── Taxas
└── ID Trade
Painel Direito
text
📈 Gráfico Candlestick
├── 100 velas de 1min
├── Preço atual em tempo real
├── Linha de entrada (quando posicionado)
├── Cores: Verde (alta), Vermelho (baixa)

📋 Logs do Console
├── Logs coloridos por tipo
├── Scroll automático
├── Filtros por importância
└── Timestamp automático
⚠️ Gerenciamento de Risco
Proteções Implementadas
Stop Loss Múltiplo

Principal: -1.5% no preço

Emergência: -3.0% (fallback)

Técnico: Sinal SELL da análise

Verificação Contínua

Monitoramento a cada 1 segundo

3 camadas de verificação

Dead man's switch

Limites Operacionais

Capital máximo por trade: 90%

Quantidade mínima: 1 DOGE

Score mínimo: 80%

Prevenção de Erros

Rate limiting (100ms entre requests)

Tratamento de exceções robusto

Sistema de fallback

Logs detalhados para debugging

Taxas Consideradas
text
Compra: 0.1% (taker fee)
Venda: 0.1% (taker fee)
Total por trade: 0.2%

Exemplo com $2.00:
- TP bruto: +0.4% (+$0.008)
- Taxas: -0.2% (-$0.004)
- TP líquido: +0.2% (+$0.004)
📊 Estrutura do Projeto
text
smart-crypto-bot/
├── 📁 src/
│   ├── 📄 main.py                 # Ponto de entrada
│   ├── 📄 trading_bot.py          # Lógica principal do bot
│   ├── 📄 trading_strategy.py     # Estratégia e análise técnica
│   ├── 📄 binance_client.py       # Cliente Binance API
│   ├── 📄 config.py              # Configurações
│   ├── 📄 modern_interface.py    # Interface gráfica
│   └── 📄 __init__.py
├── 📁 data/                       # Dados históricos (opcional)
├── 📁 logs/                       # Logs de operação
├── 📄 .env                       # Variáveis de ambiente
├── 📄 .env.example              # Exemplo de configuração
├── 📄 requirements.txt          # Dependências Python
├── 📄 README.md                 # Este arquivo
└── 📄 LICENSE                   # Licença MIT
Dependências Principais
txt
binance-client==1.0.0
pandas==2.0.0
numpy==1.24.0
matplotlib==3.7.0
python-dotenv==1.0.0
🚀 Uso
1. Modo Testnet (Recomendado para testes)
bash
# Configure TESTNET_MODE=True no .env
python main.py
2. Modo Produção (Cuidado!)
bash
# Configure TESTNET_MODE=False no .env
# Use chaves API reais da Binance
python main.py
3. Interface Gráfica
Ao iniciar, a interface abrirá automaticamente:

Configure suas chaves no .env

Clique em "INICIAR TRADING AUTOMÁTICO"

Monitore os logs e gráficos

Use os controles para ajustar parâmetros

4. Comandos de Debug
python
# Testar conexão Binance
python -c "from binance_client import BinanceClient; c = BinanceClient(); print(c.get_usdt_balance())"

# Verificar configuração
python -c "from config import Config; print(Config.validate_config())"
🔍 Logs e Monitoramento
Tipos de Logs
text
🎯 Trade Signals   - Decisões de compra/venda
📊 Análise         - Dados técnicos e scores
💰 Financeiro      - Saldos, P&L, taxas
⚠️  Alertas        - Avisos importantes
❌ Erros          - Problemas e exceções
✅ Confirmações   - Ordens executadas
Exemplo de Logs
text
🔍 Analisando DOGEUSDT para oportunidades de dip...
📊 DOGEUSDT Análise Completa:
   💰 Preço: $0.149200
   📉 Dip: 4.2%
   🛡️  Dist. Suporte: 1.2%
   ⚖️  R/R: 2.5
   📈 SMA50: $0.147500 (+1.15%)
⭐ OPORTUNIDADE DOGE DETECTADA! Score: 0.78
🎯 OPORTUNIDADE DOGEUSDT:
   📊 Símbolo: DOGEUSDT
   📉 Dip: 4.2%
   💰 Preço: $0.149200
✅ COMPRA DOGE EXECUTADA!
   🎯 13 DOGE @ $0.149200
🔍 MONITORAMENTO DOGEUSDT:
   📊 13 DOGE
   💰 Entrada: $0.149200
   📈 Atual: $0.150000 (+0.54%)
🎯 TAKE PROFIT DOGE ATIVADO!
✅ VENDA CONCLUÍDA:
   💰 Lucro Líquido: +$0.00415
Monitoramento em Produção
Console integrado na interface

Logs coloridos para fácil identificação

Gráfico em tempo real

Histórico completo de trades

Estatísticas de performance

🤝 Contribuição
Contribuições são bem-vindas! Siga estes passos:

Fork o projeto

Crie uma branch para sua feature

bash
git checkout -b feature/nova-feature
Commit suas mudanças

bash
git commit -m 'Adiciona nova feature'
Push para a branch

bash
git push origin feature/nova-feature
Abra um Pull Request

Áreas para Melhoria
Backtesting engine

Machine learning para ajuste de parâmetros

Suporte a mais exchanges

Dashboard web

Alertas por Telegram/Email

Estratégias alternativas

📄 Licença
Este projeto está licenciado sob a Licença MIT - veja o arquivo LICENSE para detalhes.

text
MIT License

Copyright (c) 2024 Smart Crypto Bot

Permissão é concedida, gratuitamente, a qualquer pessoa que obtenha uma cópia
deste software e dos arquivos de documentação associados (o "Software"), para lidar
no Software sem restrição, incluindo, sem limitação, os direitos de usar, copiar,
modificar, mesclar, publicar, distribuir, sublicenciar e/ou vender cópias do Software...
⚠️ Isenção de Responsabilidade
Este software é fornecido "como está", sem garantia de qualquer tipo, expressa ou implícita. O trading de criptomoedas envolve riscos significativos, incluindo a perda total do capital investido.

Não é aconselhamento financeiro

Teste extensivamente em testnet antes de usar com capital real

Comece com pequenas quantias

Monitore constantemente as operações

Você é responsável por suas próprias decisões de trading

<div align="center">
Desenvolvido com ❤️ para a comunidade crypto

Reportar Bug •
Solicitar Feature •
⭐ Dar uma Estrela