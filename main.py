from modern_interface import ModernTradingInterface
import tkinter as tk
from config import Config
import logging

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    try:
        # Valida configuração primeiro
        if not Config.validate_config():
            print("❌ Por favor, configure suas chaves API no arquivo .env")
            input("Pressione Enter para sair...")
            exit(1)
            
        print("🚀 Iniciando Smart Crypto Bot...")
        print("💡 Dica: Use a Testnet da Binance para desenvolvimento")
        print("🔗 https://testnet.binance.vision/")
        
        root = tk.Tk()
        app = ModernTradingInterface(root)
        root.mainloop()
    except Exception as e:
        print(f"❌ Erro ao iniciar aplicação: {e}")
        input("Pressione Enter para sair...")