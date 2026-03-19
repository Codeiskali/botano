import subprocess
import sys
import os
import webbrowser
import time
import threading

def print_color(text, color):
    colors = {
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'purple': '\033[95m',
        'cyan': '\033[96m',
        'end': '\033[0m'
    }
    print(f"{colors.get(color, '')}{text}{colors['end']}")

def check_dependencies():
    print_color("📦 Verificando dependências...", 'cyan')
    
    try:
        import fastapi
        print_color("✅ FastAPI instalado", 'green')
    except:
        print_color("❌ FastAPI não encontrado. Instalando...", 'yellow')
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
        print_color("✅ Dependências instaladas!", 'green')
    
    try:
        from playwright.sync_api import sync_playwright
        print_color("✅ Playwright instalado", 'green')
    except:
        print_color("❌ Playwright não encontrado. Instalando...", 'yellow')
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print_color("✅ Playwright instalado!", 'green')

def run_backend():
    print_color("\n🚀 Iniciando Backend (FastAPI)...", 'cyan')
    os.chdir('backend')
    subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--reload", "--port", "8000"])
    os.chdir('..')

def run_frontend():
    time.sleep(3)  # Aguarda backend iniciar
    print_color("\n🌐 Iniciando Frontend...", 'cyan')
    os.chdir('frontend')
    
    # Abre o navegador
    webbrowser.open('http://localhost:5500')
    
    # Inicia servidor HTTP simples
    subprocess.run([sys.executable, "-m", "http.server", "5500"])
    os.chdir('..')

def main():
    print_color("""
╔══════════════════════════════════════╗
║   🎯 ANALISADOR DE APOSTAS BETANO    ║
║      Iniciando sistema completo       ║
╚══════════════════════════════════════╝
    """, 'purple')
    
    # Verifica dependências
    check_dependencies()
    
    print_color("\n📋 Instruções:", 'yellow')
    print_color("   • O backend vai rodar em: http://localhost:8000", 'yellow')
    print_color("   • O frontend vai rodar em: http://localhost:5500", 'yellow')
    print_color("   • Pressione CTRL+C em cada terminal para parar\n", 'yellow')
    
    # Inicia backend em thread separada
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Inicia frontend (bloqueante)
    run_frontend()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_color("\n\n👋 Sistema encerrado!", 'red')
        sys.exit(0)