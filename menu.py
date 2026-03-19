import os
import sys
import subprocess
import time
import webbrowser
import socket
from datetime import datetime

# Cores para o terminal
class Cores:
    VERDE = '\033[92m' if os.name != 'nt' else ''
    AMARELO = '\033[93m' if os.name != 'nt' else ''
    VERMELHO = '\033[91m' if os.name != 'nt' else ''
    AZUL = '\033[94m' if os.name != 'nt' else ''
    MAGENTA = '\033[95m' if os.name != 'nt' else ''
    CIANO = '\033[96m' if os.name != 'nt' else ''
    NEGRITO = '\033[1m' if os.name != 'nt' else ''
    RESET = '\033[0m' if os.name != 'nt' else ''

# Tenta usar colorama no Windows para cores
if os.name == 'nt':
    try:
        import colorama
        colorama.init()
        Cores.VERDE = colorama.Fore.GREEN
        Cores.AMARELO = colorama.Fore.YELLOW
        Cores.VERMELHO = colorama.Fore.RED
        Cores.AZUL = colorama.Fore.BLUE
        Cores.MAGENTA = colorama.Fore.MAGENTA
        Cores.CIANO = colorama.Fore.CYAN
        Cores.NEGRITO = colorama.Style.BRIGHT
        Cores.RESET = colorama.Style.RESET_ALL
    except ImportError:
        # Sem cores, mas funciona
        pass

# Caminhos
BASE_DIR = r"C:\Users\Yocelin\Desktop\botano"
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

# Detecta o Python correto
def get_python_path():
    # Tenta o Python do sistema
    python_paths = [
        r"C:\Users\Yocelin\AppData\Local\Python\pythoncore-3.14-64\python.exe",
        "python",
        "python3"
    ]
    
    for py in python_paths:
        if os.path.exists(py) or py in ["python", "python3"]:
            try:
                subprocess.run([py, "--version"], capture_output=True)
                return py
            except:
                continue
    
    return "python"

PYTHON = get_python_path()
print(f"Usando Python: {PYTHON}")

# Processos
backend_process = None
frontend_process = None

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_banner():
    banner = f"""
{Cores.CIANO}╔════════════════════════════════════════════════════════════╗
║        🎯 ANALISADOR DE APOSTAS - PAINEL DE CONTROLE       ║
╠════════════════════════════════════════════════════════════╣
║                                                              ║
║  {Cores.AMARELO}[1]{Cores.CIANO} INICIAR BACKEND (API)                         {Cores.CIANO}║
║  {Cores.AMARELO}[2]{Cores.CIANO} INICIAR FRONTEND (Interface)                  {Cores.CIANO}║
║  {Cores.AMARELO}[3]{Cores.CIANO} INICIAR TUDO (Backend + Frontend)             {Cores.CIANO}║
║  {Cores.AMARELO}[4]{Cores.CIANO} ABRIR NO NAVEGADOR                             {Cores.CIANO}║
║  {Cores.AMARELO}[5]{Cores.CIANO} VER STATUS DOS SERVIÇOS                        {Cores.CIANO}║
║  {Cores.AMARELO}[6]{Cores.CIANO} PARAR TODOS OS SERVIÇOS                        {Cores.CIANO}║
║  {Cores.AMARELO}[7]{Cores.CIANO} REINSTALAR DEPENDÊNCIAS                        {Cores.CIANO}║
║  {Cores.AMARELO}[8]{Cores.CIANO} SAIR                                           {Cores.CIANO}║
║                                                              ║
╚════════════════════════════════════════════════════════════╝{Cores.RESET}
"""
    print(banner)

def instalar_dependencias():
    """Instala as dependências necessárias"""
    print(f"{Cores.AZUL}📦 Instalando dependências...{Cores.RESET}")
    
    # Lista de dependências
    deps = [
        "fastapi", "uvicorn", "pydantic", "python-dotenv",
        "httpx", "beautifulsoup4", "lxml", "cachetools", 
        "playwright", "colorama"
    ]
    
    for dep in deps:
        print(f"Instalando {dep}...")
        subprocess.run([PYTHON, "-m", "pip", "install", dep])
    
    # Instala o Playwright browser
    print("Instalando Playwright browsers...")
    subprocess.run([PYTHON, "-m", "playwright", "install", "chromium"])
    
    print(f"{Cores.VERDE}✅ Dependências instaladas!{Cores.RESET}")
    time.sleep(2)

def iniciar_backend():
    """Inicia o servidor backend"""
    global backend_process
    
    print(f"{Cores.VERDE}🚀 Iniciando BACKEND...{Cores.RESET}")
    
    # Comando para iniciar o backend
    cmd = f'start "Backend" cmd /k "{PYTHON} -m uvicorn main:app --reload --port 8000"'
    os.system(f'cd /d "{BACKEND_DIR}" && {cmd}')
    
    print(f"{Cores.VERDE}✅ BACKEND iniciado em: {Cores.AZUL}http://localhost:8000{Cores.RESET}")
    time.sleep(2)

def iniciar_frontend():
    """Inicia o servidor frontend"""
    global frontend_process
    
    print(f"{Cores.VERDE}🚀 Iniciando FRONTEND...{Cores.RESET}")
    
    # Comando para iniciar o frontend
    cmd = f'start "Frontend" cmd /k "{PYTHON} -m http.server 5500"'
    os.system(f'cd /d "{FRONTEND_DIR}" && {cmd}')
    
    print(f"{Cores.VERDE}✅ FRONTEND iniciado em: {Cores.AZUL}http://localhost:5500{Cores.RESET}")
    time.sleep(2)

def iniciar_tudo():
    """Inicia backend e frontend"""
    print(f"{Cores.MAGENTA}🎯 INICIANDO TODOS OS SERVIÇOS...{Cores.RESET}")
    instalar_dependencias()
    iniciar_backend()
    time.sleep(3)
    iniciar_frontend()
    time.sleep(2)
    abrir_navegador()

def abrir_navegador():
    """Abre o navegador no frontend"""
    print(f"{Cores.VERDE}🌐 Abrindo navegador...{Cores.RESET}")
    webbrowser.open("http://localhost:5500")

def verificar_status():
    """Verifica o status dos serviços"""
    print(f"{Cores.AZUL}📊 VERIFICANDO STATUS...{Cores.RESET}\n")
    
    # Verificar backend
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8000))
    if result == 0:
        print(f"{Cores.VERDE}✅ BACKEND: Online (http://localhost:8000){Cores.RESET}")
    else:
        print(f"{Cores.VERMELHO}❌ BACKEND: Offline{Cores.RESET}")
    sock.close()
    
    # Verificar frontend
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5500))
    if result == 0:
        print(f"{Cores.VERDE}✅ FRONTEND: Online (http://localhost:5500){Cores.RESET}")
    else:
        print(f"{Cores.VERMELHO}❌ FRONTEND: Offline{Cores.RESET}")
    sock.close()
    
    input(f"\n{Cores.AMARELO}Pressione Enter para continuar...{Cores.RESET}")

def parar_tudo():
    """Para todos os serviços"""
    print(f"{Cores.VERMELHO}🛑 PARANDO SERVIÇOS...{Cores.RESET}")
    
    if os.name == 'nt':
        os.system("taskkill /F /IM python.exe >nul 2>&1")
    
    print(f"{Cores.VERDE}✅ Serviços parados!{Cores.RESET}")
    time.sleep(2)

def main():
    """Função principal"""
    
    # Verifica dependências básicas na primeira execução
    try:
        import colorama
    except ImportError:
        print("Instalando colorama para cores...")
        subprocess.run([PYTHON, "-m", "pip", "install", "colorama"])
    
    while True:
        limpar_tela()
        mostrar_banner()
        
        opcao = input(f"{Cores.VERDE}👉 Escolha uma opção (1-8): {Cores.RESET}")
        
        if opcao == '1':
            iniciar_backend()
        elif opcao == '2':
            iniciar_frontend()
        elif opcao == '3':
            iniciar_tudo()
        elif opcao == '4':
            abrir_navegador()
        elif opcao == '5':
            verificar_status()
        elif opcao == '6':
            parar_tudo()
        elif opcao == '7':
            instalar_dependencias()
        elif opcao == '8':
            print(f"{Cores.AMARELO}👋 Encerrando...{Cores.RESET}")
            parar_tudo()
            break
        else:
            print(f"{Cores.VERMELHO}❌ Opção inválida!{Cores.RESET}")
            time.sleep(2)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Cores.AMARELO}👋 Sistema encerrado{Cores.RESET}")
        parar_tudo()