import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np
from datetime import datetime
from trading_bot import SmartTradingBot
from binance_client import BinanceClient
from config import Config
import sys
import io
from contextlib import redirect_stdout

class ConsoleRedirector(io.StringIO):
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget
        self.buffer = ""
        
    def write(self, message):
        self.buffer += message
        if '\n' in self.buffer:
            lines = self.buffer.split('\n')
            for line in lines[:-1]:
                if line.strip():
                    self.text_widget.insert(tk.END, line + '\n')
                    self.apply_colors(line)
            self.buffer = lines[-1]
        self.text_widget.see(tk.END)
        
    def apply_colors(self, line):
        if '🚨' in line or 'EMERGÊNCIA' in line or 'VENDIDO' in line:
            self.text_widget.tag_add("emergency", "end-2l", "end-1l")
        elif '❌' in line or 'ERRO' in line or 'Falha' in line:
            self.text_widget.tag_add("error", "end-2l", "end-1l")
        elif '✅' in line or 'SUCESSO' in line or 'EXECUTADA' in line:
            self.text_widget.tag_add("success", "end-2l", "end-1l")
        elif '🎯' in line or 'COMPRA' in line or 'VENDA' in line:
            self.text_widget.tag_add("trade", "end-2l", "end-1l")
        elif '💰' in line or 'SALDO' in line or 'LUCRO' in line:
            self.text_widget.tag_add("money", "end-2l", "end-1l")
        elif '📊' in line or 'ANALISANDO' in line or 'SINAL' in line:
            self.text_widget.tag_add("analysis", "end-2l", "end-1l")
        elif '⚠️' in line or 'AVISO' in line or 'CUIDADO' in line:
            self.text_widget.tag_add("warning", "end-2l", "end-1l")
            
    def flush(self):
        pass

class ModernTradingInterface:
    def __init__(self, root):
        self.root = root
        self.bot = SmartTradingBot()
        self.client = BinanceClient()
        self.binance_trade_history = []
        
        self.setup_modern_ui()
        self.setup_console_redirect()
        self.update_data()
        
    def setup_console_redirect(self):
        self.console_output = tk.Text(
            self.console_frame, 
            bg='#1e1e1e', 
            fg='#ffffff',
            font=('Consolas', 9),
            wrap=tk.WORD,
            height=12
        )
        self.console_output.pack(fill=tk.BOTH, expand=True)
        
        # 🔴 ADICIONAR COR PARA EMERGÊNCIA
        self.console_output.tag_config("emergency", foreground='#ff0000', background='#330000')
        self.console_output.tag_config("error", foreground='#ff4444')
        self.console_output.tag_config("success", foreground='#00ff88')
        self.console_output.tag_config("trade", foreground='#ffff00')
        self.console_output.tag_config("money", foreground='#00aaff')
        self.console_output.tag_config("analysis", foreground='#ffaa00')
        self.console_output.tag_config("warning", foreground='#ffaa00')
        
        console_scrollbar = ttk.Scrollbar(self.console_frame, orient=tk.VERTICAL, command=self.console_output.yview)
        self.console_output.configure(yscrollcommand=console_scrollbar.set)
        console_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.redirector = ConsoleRedirector(self.console_output)
        sys.stdout = self.redirector
        
    def setup_modern_ui(self):
        self.root.title("💰 Smart Crypto Bot - Binance")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1e1e1e')
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Modern.TFrame', background='#1e1e1e')
        style.configure('Modern.TLabel', background='#1e1e1e', foreground='white', font=('Arial', 10))
        style.configure('Title.TLabel', background='#1e1e1e', foreground='#00ff88', font=('Arial', 16, 'bold'))
        style.configure('Green.TButton', background='#00aa55', foreground='white')
        style.configure('Red.TButton', background='#aa5555', foreground='white')
        style.configure('Yellow.TButton', background='#ffaa00', foreground='black')
        style.configure('Emergency.TButton', background='#ff0000', foreground='white', font=('Arial', 10, 'bold'))  # 🔴 BOTÃO DE EMERGÊNCIA
        style.configure('Modern.TLabelframe', background='#1e1e1e', foreground='white')
        style.configure('Modern.TLabelframe.Label', background='#1e1e1e', foreground='white')
        
        # Header
        header_frame = ttk.Frame(self.root, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(header_frame, text="🤖 SMART CRYPTO BOT", style='Title.TLabel').pack(side=tk.LEFT)
        
        self.mode_var = tk.StringVar(value="TESTNET")
        mode_label = ttk.Label(header_frame, textvariable=self.mode_var, style='Modern.TLabel',
                              font=('Arial', 12, 'bold'), foreground='#ffff00')
        mode_label.pack(side=tk.RIGHT)
        
        # Main container
        main_container = ttk.Frame(self.root, style='Modern.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel
        left_panel = ttk.Frame(main_container, style='Modern.TFrame')
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Portfolio Info
        portfolio_frame = ttk.LabelFrame(left_panel, text="📊 Portfólio", padding=15, style='Modern.TLabelframe')
        portfolio_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.setup_portfolio_info(portfolio_frame)
        
        # Trading Controls
        controls_frame = ttk.LabelFrame(left_panel, text="🎮 Controles", padding=15, style='Modern.TLabelframe')
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.setup_trading_controls(controls_frame)
        
        # Binance Trade History
        history_frame = ttk.LabelFrame(left_panel, text="📋 Histórico Completo Binance", padding=15, style='Modern.TLabelframe')
        history_frame.pack(fill=tk.BOTH, expand=True)
        
        self.setup_binance_history_display(history_frame)
        
        # Right panel
        right_panel = ttk.Frame(main_container, style='Modern.TFrame')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Chart
        chart_frame = ttk.LabelFrame(right_panel, text="📈 Gráfico de Candles - DOGEUSDT com SMAs", padding=15, style='Modern.TLabelframe')
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.setup_candlestick_chart(chart_frame)
        
        # Console Output
        console_frame = ttk.LabelFrame(right_panel, text="📋 Logs do Console", padding=15, style='Modern.TLabelframe')
        console_frame.pack(fill=tk.BOTH, expand=True)
        self.console_frame = console_frame
        
    def setup_portfolio_info(self, parent):
        info_grid = ttk.Frame(parent, style='Modern.TFrame')
        info_grid.pack(fill=tk.X)
        
        labels = [
            'Saldo USDT:', 'Saldo DOGE:', 'Posição:', 'Symbol:', 
            'Preço Entrada:', 'P&L Atual:', 'Win Rate:', 
            'Total Trades:', 'Taxas Totais:', 'Lucro Total:'
        ]
        
        self.portfolio_vars = {}
        for i, label in enumerate(labels):
            row = i // 2
            col = (i % 2) * 2
            
            ttk.Label(info_grid, text=label, style='Modern.TLabel').grid(
                row=row, column=col, sticky=tk.W, padx=(0, 5), pady=2)
            
            var = tk.StringVar(value="---")
            
            if 'P&L' in label:
                color = '#00ff88'
            elif 'Lucro Total' in label:
                color = '#00ff88'  
            elif 'Taxas Totais' in label:
                color = '#ff4444'
            elif 'Win Rate' in label:
                color = '#ffff00'
            elif 'Saldo DOGE' in label:
                color = '#00aaff'
            else:
                color = '#00ff88'
                
            value_label = ttk.Label(info_grid, textvariable=var, style='Modern.TLabel',
                                  font=('Arial', 9, 'bold'), foreground=color)
            value_label.grid(row=row, column=col+1, sticky=tk.W, padx=(0, 15), pady=2)
            
            key = label.lower().replace(' ', '_').replace(':', '').replace('&', '_')
            self.portfolio_vars[key] = var

    def setup_trading_controls(self, parent):
        controls_frame = ttk.Frame(parent, style='Modern.TFrame')
        controls_frame.pack(fill=tk.X, pady=10)
        
        # 🔴 BOTÃO DE EMERGÊNCIA (GRANDE E VISÍVEL)
        self.emergency_btn = ttk.Button(
            controls_frame, 
            text="🚨 VENDA DE EMERGÊNCIA 🚨", 
            command=self.emergency_sell,
            style='Emergency.TButton',
            width=30
        )
        self.emergency_btn.pack(pady=5)
        
        # Status da posição
        self.position_status_var = tk.StringVar(value="Posição: Nenhuma")
        position_status = ttk.Label(controls_frame, textvariable=self.position_status_var, 
                                  style='Modern.TLabel', font=('Arial', 10, 'bold'), foreground='#ffff00')
        position_status.pack(pady=2)
        
        # Botão de trading automático
        self.auto_trade_btn = ttk.Button(
            controls_frame, 
            text="🔴 INICIAR TRADING (100% SALDO)", 
            command=self.toggle_auto_trading,
            style='Red.TButton',
            width=30
        )
        self.auto_trade_btn.pack(pady=5)
        
        self.auto_status_var = tk.StringVar(value="Trading: DESATIVADO")
        status_label = ttk.Label(controls_frame, textvariable=self.auto_status_var, 
                               style='Modern.TLabel', font=('Arial', 10, 'bold'))
        status_label.pack(pady=5)
        
        # Controles adicionais
        extra_controls = ttk.Frame(controls_frame, style='Modern.TFrame')
        extra_controls.pack(pady=5)
        
        clear_console_btn = ttk.Button(
            extra_controls,
            text="🧹 Limpar Console",
            command=self.clear_console,
            style='Yellow.TButton',
            width=15
        )
        clear_console_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_history_btn = ttk.Button(
            extra_controls,
            text="🔄 Atualizar Histórico",
            command=self.load_binance_trade_history,
            style='Green.TButton',
            width=18
        )
        refresh_history_btn.pack(side=tk.LEFT, padx=5)
        
        # Venda manual normal
        manual_sell_btn = ttk.Button(
            extra_controls,
            text="⏹️ Venda Manual",
            command=self.manual_close_position,
            style='Green.TButton',
            width=15
        )
        manual_sell_btn.pack(side=tk.LEFT, padx=5)
        
        risk_frame = ttk.Frame(controls_frame, style='Modern.TFrame')
        risk_frame.pack(pady=5)
        
        ttk.Label(risk_frame, text="Risco por trade:", style='Modern.TLabel').pack(side=tk.LEFT)
        
        self.risk_var = tk.StringVar(value="100%")
        risk_combo = ttk.Combobox(
            risk_frame, 
            textvariable=self.risk_var,
            values=["50%", "80%", "100%"],
            width=8,
            state="readonly"
        )
        risk_combo.pack(side=tk.LEFT, padx=5)
        
        def update_risk(*args):
            risk_value = self.risk_var.get().replace('%', '')
            Config.MAX_POSITION_PERCENT = float(risk_value) / 100
            print(f"🎯 Risco atualizado para: {risk_value}% do saldo")
        
        self.risk_var.trace('w', update_risk)

    def emergency_sell(self):
        """🚨 VENDA DE EMERGÊNCIA - Fecha posição imediatamente"""
        if not self.bot.position_opened:
            messagebox.showwarning("Sem Posição", "Não há posição aberta para venda de emergência.")
            return
        
        # 🔴 CONFIRMAÇÃO COM AVISO FORTE
        confirm = messagebox.askyesno(
            "🚨 VENDA DE EMERGÊNCIA 🚨",
            "ATENÇÃO: VENDA DE EMERGÊNCIA!\n\n"
            "Deseja fechar a posição IMEDIATAMENTE?\n\n"
            f"Símbolo: {self.bot.current_symbol}\n"
            f"Quantidade: {self.bot.position_size} DOGE\n"
            f"Preço Entrada: ${self.bot.entry_price:.6f}\n\n"
            "⚠️  Esta ação NÃO considera P&L\n"
            "⚠️  A venda será executada AGORA\n"
            "⚠️  Pode resultar em PERDA Imediata\n\n"
            "CONFIRMAR VENDA DE EMERGÊNCIA?"
        )
        
        if confirm:
            try:
                # 🔴 Executar venda de emergência
                success = self.bot.emergency_sell_all()
                
                if success:
                    messagebox.showinfo(
                        "Venda de Emergência Concluída",
                        "✅ VENDA DE EMERGÊNCIA EXECUTADA COM SUCESSO!\n\n"
                        "A posição foi fechada imediatamente.\n"
                        "Verifique o console para detalhes."
                    )
                else:
                    messagebox.showerror(
                        "Erro na Venda de Emergência",
                        "❌ FALHA NA VENDA DE EMERGÊNCIA!\n\n"
                        "A posição pode não ter sido fechada.\n"
                        "Verifique o console e tente novamente."
                    )
                    
            except Exception as e:
                messagebox.showerror("Erro", f"Erro na venda de emergência: {e}")

    def manual_close_position(self):
        """Venda manual normal (com confirmação)"""
        if not self.bot.position_opened:
            messagebox.showinfo("Sem Posição", "Não há posição aberta para fechar.")
            return
        
        # Obter preço atual para mostrar na confirmação
        try:
            price_info = self.client.get_symbol_price(self.bot.current_symbol)
            current_price = float(price_info['price']) if price_info and 'price' in price_info else self.bot.entry_price
            pnl_percent = ((current_price - self.bot.entry_price) / self.bot.entry_price) * 100
        except:
            current_price = self.bot.entry_price
            pnl_percent = 0
        
        confirm = messagebox.askyesno(
            "Fechar Posição Manualmente",
            f"Deseja fechar a posição manualmente?\n\n"
            f"Símbolo: {self.bot.current_symbol}\n"
            f"Quantidade: {self.bot.position_size}\n"
            f"Preço Entrada: ${self.bot.entry_price:.6f}\n"
            f"Preço Atual: ${current_price:.6f}\n"
            f"P&L Atual: {pnl_percent:+.2f}%\n\n"
            "Esta é uma venda NORMAL (não emergencial)."
        )
        
        if confirm:
            try:
                self.bot.close_position("MANUAL", current_price)
                messagebox.showinfo("Sucesso", "Posição fechada com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao fechar posição: {e}")

    def setup_binance_history_display(self, parent):
        history_controls = ttk.Frame(parent, style='Modern.TFrame')
        history_controls.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(history_controls, text="Símbolo:", style='Modern.TLabel').pack(side=tk.LEFT)
        
        self.history_symbol_var = tk.StringVar(value="DOGEUSDT")
        symbol_combo = ttk.Combobox(
            history_controls,
            textvariable=self.history_symbol_var,
            values=["DOGEUSDT"],
            width=12,
            state="readonly"
        )
        symbol_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(history_controls, text="Limite:", style='Modern.TLabel').pack(side=tk.LEFT, padx=(20, 5))
        
        self.history_limit_var = tk.StringVar(value="50")
        limit_combo = ttk.Combobox(
            history_controls,
            textvariable=self.history_limit_var,
            values=["10", "25", "50", "100", "500"],
            width=8,
            state="readonly"
        )
        limit_combo.pack(side=tk.LEFT, padx=5)
        
        columns = ('Data', 'Symbol', 'Side', 'Preço', 'Quantidade', 'Total', 'Taxa', 'ID')
        self.binance_history_tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)
        
        self.binance_history_tree.heading('Data', text='Data')
        self.binance_history_tree.heading('Symbol', text='Symbol')
        self.binance_history_tree.heading('Side', text='Side')
        self.binance_history_tree.heading('Preço', text='Preço')
        self.binance_history_tree.heading('Quantidade', text='Quantidade')
        self.binance_history_tree.heading('Total', text='Total')
        self.binance_history_tree.heading('Taxa', text='Taxa')
        self.binance_history_tree.heading('ID', text='ID')
        
        self.binance_history_tree.column('Data', width=120)
        self.binance_history_tree.column('Symbol', width=80)
        self.binance_history_tree.column('Side', width=60)
        self.binance_history_tree.column('Preço', width=80)
        self.binance_history_tree.column('Quantidade', width=80)
        self.binance_history_tree.column('Total', width=90)
        self.binance_history_tree.column('Taxa', width=70)
        self.binance_history_tree.column('ID', width=80)
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.binance_history_tree.yview)
        self.binance_history_tree.configure(yscrollcommand=scrollbar.set)
        self.binance_history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def setup_candlestick_chart(self, parent):
        self.fig = Figure(figsize=(10, 7), facecolor='#1e1e1e')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#2d2d2d')
        
        self.ax.tick_params(colors='white')
        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')
        self.ax.title.set_color('white')
        
        self.ax.grid(True, color='gray', alpha=0.2)
        
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def update_data(self):
        try:
            # 🚨 MONITORAMENTO FORÇADO
            if hasattr(self.bot, 'position_opened') and self.bot.position_opened:
                print("🔄 MONITORAMENTO FORÇADO DA POSIÇÃO...")
                self.bot.monitor_current_position()

            # Atualiza informações
            portfolio = self.bot.get_portfolio_info()
            
            self.portfolio_vars['saldo_usdt'].set(f"${portfolio.get('usdt_balance', 0):.6f}")
            
            # Saldo DOGE
            doge_balance = self.get_doge_balance()
            self.portfolio_vars['saldo_doge'].set(f"{doge_balance:.2f} DOGE")
            
            # 🔴 ATUALIZAR STATUS DA POSIÇÃO
            if portfolio.get('position_opened'):
                self.position_status_var.set(f"Posição: ABERTA ({portfolio['position_size']} DOGE)")
                self.position_status_var.set(f"Posição: ABERTA ({portfolio['position_size']} DOGE)")
                # Habilitar botão de emergência
                self.emergency_btn.config(state=tk.NORMAL)
            else:
                self.position_status_var.set("Posição: Nenhuma")
                # Desabilitar botão de emergência se não há posição
                self.emergency_btn.config(state=tk.DISABLED)
            
            self.portfolio_vars['posição'].set("ABERTA" if portfolio.get('position_opened') else "FECHADA")
            self.portfolio_vars['symbol'].set(portfolio.get('current_symbol', '---'))
            self.portfolio_vars['preço_entrada'].set(f"${portfolio.get('entry_price', 0):.6f}")
            
            # P&L atual
            if portfolio.get('position_opened') and self.bot.current_symbol:
                price_info = self.client.get_symbol_price(self.bot.current_symbol)
                if price_info and 'price' in price_info:
                    current_price = float(price_info['price'])
                    pnl_percent = ((current_price - portfolio['entry_price']) / portfolio['entry_price']) * 100 if portfolio['entry_price'] != 0 else 0
                    self.portfolio_vars['p_l_atual'].set(f"{pnl_percent:+.4f}%")
                else:
                    self.portfolio_vars['p_l_atual'].set("---")
            else:
                self.portfolio_vars['p_l_atual'].set("---")
            
            # Estatísticas
            self.portfolio_vars['win_rate'].set(f"{portfolio.get('win_rate', 0):.1f}%")
            self.portfolio_vars['total_trades'].set(f"{portfolio.get('total_trades', 0)}")
            self.portfolio_vars['taxas_totais'].set(f"${portfolio.get('total_fees', 0):.6f}")
            
            total_pnl = portfolio.get('total_net_pnl', 0)
            self.portfolio_vars['lucro_total'].set(f"${total_pnl:+.6f}")
            
            # Modo
            mode = "PRODUÇÃO" if portfolio.get('production_mode', False) else "TESTNET"
            self.mode_var.set(f"Modo: {mode}")
            
            # Gráfico
            self.update_candlestick_chart()
            
            # Histórico
            if hasattr(self, 'last_history_update'):
                time_since_update = (datetime.now() - self.last_history_update).total_seconds()
                if time_since_update > 30:
                    self.load_binance_trade_history()
            else:
                self.load_binance_trade_history()
            
            # Trading decision
            if self.bot.auto_trading:
                self.bot.execute_trading_decision()
            
        except Exception as e:
            print(f"Erro na atualização: {e}")
        
        # Próxima atualização
        self.root.after(Config.UPDATE_INTERVAL, self.update_data)

    def update_candlestick_chart(self):
        try:
            self.ax.clear()
            
            symbol = 'DOGEUSDT'
            
            klines = self.client.get_klines(symbol, '1m', 100)
            
            if not klines or len(klines) < 20:
                self.ax.text(0.5, 0.5, 'Aguardando dados...', 
                           horizontalalignment='center', verticalalignment='center',
                           transform=self.ax.transAxes, color='yellow', fontsize=14)
                self.ax.set_title('DOGEUSDT - Aguardando Dados', color='white')
                self.ax.set_facecolor('#2d2d2d')
                self.canvas.draw()
                return
            
            dates = []
            opens, highs, lows, closes = [], [], [], []
            
            for i, kline in enumerate(klines):
                opens.append(float(kline[1]))
                highs.append(float(kline[2]))
                lows.append(float(kline[3]))
                closes.append(float(kline[4]))
                dates.append(i)
            
            num_points = len(dates)
            
            # 🎯 CALCULA SMAS
            sma_periods = [5, 20, 50]
            sma_data = {}
            
            for period in sma_periods:
                if num_points >= period:
                    sma_values = []
                    for i in range(num_points):
                        if i < period - 1:
                            sma_values.append(np.nan)
                        else:
                            start_idx = i - period + 1
                            end_idx = i + 1
                            sma_values.append(np.mean(closes[start_idx:end_idx]))
                    sma_data[f'SMA_{period}'] = sma_values
            
            # 🎯 PLOTA CANDLES
            for i in range(num_points):
                color = '#00ff88' if closes[i] >= opens[i] else '#ff4444'
                
                # Mecha
                self.ax.plot([i, i], [lows[i], highs[i]], color='white', 
                           linewidth=0.8, alpha=0.5)
                
                # Corpo
                open_val, close_val = opens[i], closes[i]
                body_bottom = min(open_val, close_val)
                body_top = max(open_val, close_val)
                body_height = body_top - body_bottom
                
                if body_height > 0:
                    from matplotlib.patches import Rectangle
                    rect = Rectangle((i - 0.3, body_bottom), 0.6, body_height,
                                   facecolor=color, edgecolor=color, alpha=0.8)
                    self.ax.add_patch(rect)
                else:
                    self.ax.plot([i - 0.3, i + 0.3], [body_bottom, body_bottom], 
                               color=color, linewidth=2)
            
            # 🎯 PLOTA SMAS
            sma_colors = {
                'SMA_5': '#FF6B6B',
                'SMA_20': '#4ECDC4',
                'SMA_50': '#96CEB4'
            }
            
            for sma_key, color in sma_colors.items():
                if sma_key in sma_data:
                    sma_values = sma_data[sma_key]
                    
                    valid_indices = []
                    valid_values = []
                    
                    for i, value in enumerate(sma_values):
                        if not np.isnan(value):
                            valid_indices.append(i)
                            valid_values.append(value)
                    
                    if valid_indices:
                        self.ax.plot(valid_indices, valid_values, 
                                   color=color,
                                   linewidth=2,
                                   alpha=0.8,
                                   label=sma_key)
            
            # 🎯 CONFIGURAÇÕES
            current_price = closes[-1] if closes else 0
            mode = "PRODUÇÃO" if self.bot.production_mode else "TESTNET"
            
            self.ax.set_title(f'DOGEUSDT - Candlestick (1m) com SMAs | Preço: ${current_price:.6f} | Modo: {mode}', 
                            color='white', fontsize=14)
            self.ax.set_ylabel('Preço (USDT)', color='white', fontsize=11)
            self.ax.set_xlabel('Candles (últimos 100)', color='white', fontsize=11)
            
            if num_points > 10:
                step = max(1, num_points // 8)
                indices = list(range(0, num_points, step))
                if indices[-1] != num_points - 1:
                    indices.append(num_points - 1)
                self.ax.set_xticks(indices)
                self.ax.set_xticklabels([f'{i+1}' for i in indices], color='white')
            else:
                self.ax.set_xticks(range(num_points))
                self.ax.set_xticklabels([f'{i+1}' for i in range(num_points)], color='white')
            
            # Linha de entrada
            if self.bot.position_opened and self.bot.current_symbol == symbol:
                entry_price = self.bot.entry_price
                self.ax.axhline(y=entry_price, color='yellow', linestyle='--',
                              linewidth=2.5, alpha=0.9, label=f'Entrada: ${entry_price:.6f}')
                
                if current_price and entry_price:
                    pnl_percent = ((current_price - entry_price) / entry_price) * 100
                    pnl_color = '#00ff88' if pnl_percent >= 0 else '#ff4444'
                    pnl_text = f'P&L: {pnl_percent:+.2f}%'
                    self.ax.text(0.98, 0.02, pnl_text,
                               transform=self.ax.transAxes,
                               fontsize=11,
                               color=pnl_color,
                               verticalalignment='bottom',
                               horizontalalignment='right',
                               bbox=dict(boxstyle='round', facecolor='#1e1e1e', alpha=0.8))
            
            # 🎯 VISUAL
            self.ax.grid(True, color='gray', alpha=0.2)
            self.ax.set_facecolor('#2d2d2d')
            self.ax.tick_params(colors='white')
            
            self.ax.legend(facecolor='#1e1e1e', edgecolor='white',
                         labelcolor='white', fontsize=10, loc='upper left')
            
            all_values = []
            all_values.extend(highs)
            all_values.extend(lows)
            
            for sma_key in sma_data.keys():
                sma_vals = [v for v in sma_data[sma_key] if not np.isnan(v)]
                all_values.extend(sma_vals)
            
            if all_values:
                y_min = min(all_values) * 0.999
                y_max = max(all_values) * 1.001
                self.ax.set_ylim(y_min, y_max)
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            print(f"❌ Erro no gráfico de candles: {e}")
            
            self.ax.clear()
            self.ax.text(0.5, 0.5, f'Erro no gráfico:\n{str(e)[:50]}', 
                       horizontalalignment='center', verticalalignment='center',
                       transform=self.ax.transAxes, color='red', fontsize=10)
            self.ax.set_facecolor('#2d2d2d')
            self.canvas.draw()

    def load_binance_trade_history(self):
        try:
            symbol = self.history_symbol_var.get()
            limit = int(self.history_limit_var.get())
            
            print(f"📋 Carregando histórico de trades para {symbol}...")
            
            trades = self.client.get_my_trades(symbol, limit)
            
            if trades:
                for item in self.binance_history_tree.get_children():
                    self.binance_history_tree.delete(item)
                
                trades.sort(key=lambda x: x['time'], reverse=True)
                
                for trade in trades:
                    timestamp = datetime.fromtimestamp(trade['time'] / 1000)
                    date_str = timestamp.strftime("%d/%m %H:%M")
                    
                    side = "BUY" if trade['isBuyer'] else "SELL"
                    price = float(trade['price'])
                    quantity = float(trade['qty'])
                    total = float(trade['quoteQty'])
                    fee = float(trade['commission'])
                    fee_asset = trade['commissionAsset']
                    
                    item_id = self.binance_history_tree.insert('', 'end', values=(
                        date_str,
                        trade['symbol'],
                        side,
                        f"${price:.6f}",
                        f"{quantity:.2f}",
                        f"${total:.6f}",
                        f"{fee:.6f} {fee_asset}",
                        trade['id']
                    ))
                    
                    if side == "BUY":
                        self.binance_history_tree.item(item_id, tags=('buy',))
                    else:
                        self.binance_history_tree.item(item_id, tags=('sell',))
                
                self.binance_history_tree.tag_configure('buy', background='#1e3a1e')
                self.binance_history_tree.tag_configure('sell', background='#3a1e1e')
                
                self.last_history_update = datetime.now()
                print(f"✅ Histórico carregado: {len(trades)} trades")
                
            else:
                print("❌ Nenhum trade encontrado")
                
        except Exception as e:
            print(f"❌ Erro ao carregar histórico: {e}")

    def get_doge_balance(self):
        try:
            account_info = self.client.get_account_info()
            if account_info and 'balances' in account_info:
                for balance in account_info['balances']:
                    if balance['asset'] == 'DOGE':
                        doge_balance = float(balance['free'])
                        return doge_balance
            return 0.0
        except Exception as e:
            print(f"❌ Erro ao obter saldo DOGE: {e}")
            return 0.0

    def clear_console(self):
        self.console_output.delete(1.0, tk.END)
        print("🧹 Console limpo!")

    def toggle_auto_trading(self):
        if not self.bot.auto_trading:
            self.bot.set_auto_trading(True)
            self.auto_trade_btn.config(text="🟢 PARAR TRADING (100% SALDO)", style='Green.TButton')
            self.auto_status_var.set("Trading: ATIVADO ✅")
            print("\n" + "="*60)
            print("🚀 TRADING INICIADO COM 100% DO SALDO!")
            print("⚡ O bot usará TODO o saldo USDT disponível")
            print(f"🎯 Score mínimo: {Config.ENTRY_SCORE_THRESHOLD:.2f}")
            print(f"🔢 Confirmações mínimas: {Config.MIN_CONFIRMATIONS}")
            print("="*60 + "\n")
        else:
            self.bot.set_auto_trading(False)
            self.auto_trade_btn.config(text="🔴 INICIAR TRADING (100% SALDO)", style='Red.TButton')
            self.auto_status_var.set("Trading: DESATIVADO ❌")
            print("\n🛑 TRADING PARADO!\n")

    def on_closing(self):
        if messagebox.askokcancel("Sair", "Deseja realmente sair?"):
            sys.stdout = sys.__stdout__
            
            # 🔴 VERIFICAR SE TEM POSIÇÃO ABERTA
            if hasattr(self.bot, 'position_opened') and self.bot.position_opened:
                response = messagebox.askyesnocancel(
                    "Posição Aberta",
                    "⚠️  Você tem uma posição aberta!\n\n"
                    "Deseja fechar a posição antes de sair?\n\n"
                    "• SIM: Fechar normalmente\n"
                    "• NÃO: Venda de Emergência\n"
                    "• CANCELAR: Voltar ao programa"
                )
                
                if response is True:  # Fechar normalmente
                    try:
                        price_info = self.client.get_symbol_price(self.bot.current_symbol)
                        if price_info and 'price' in price_info:
                            current_price = float(price_info['price'])
                            self.bot.close_position("SAIDA_PROGRAMA", current_price)
                    except:
                        pass
                        
                elif response is False:  # Venda de emergência
                    try:
                        self.bot.emergency_sell_all()
                    except:
                        pass
            
            self.root.destroy()

def main():
    try:
        root = tk.Tk()
        app = ModernTradingInterface(root)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        if app.bot.production_mode:
            messagebox.showwarning(
                "MODO PRODUÇÃO ATIVADO",
                "🚨 ATENÇÃO: MODO PRODUÇÃO ATIVADO!\n\n"
                "Todas as transações serão REAIS na Binance.\n"
                "Você está operando com dinheiro REAL!\n\n"
                "• Certifique-se de que entende os riscos\n"
                "• Comece com valores pequenos\n"
                "• Monitore constantemente\n"
                "• Use o botão de EMERGÊNCIA se necessário"
            )
        
        root.mainloop()
    except Exception as e:
        print(f"❌ Erro fatal na aplicação: {e}")
        messagebox.showerror("Erro Fatal", f"A aplicação encontrou um erro:\n{e}")

if __name__ == "__main__":
    main()