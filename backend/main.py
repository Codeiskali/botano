# ==============================================
# 🎯 SUPER BOT - ANALISADOR DE APOSTAS COMPLETO
# ==============================================

import os
import sys
import subprocess
import time
import webbrowser
import socket
import threading
import json
import random
from datetime import datetime
from typing import Optional, List

# ========== PARTE 1: MODELOS DE DADOS ==========

class Odds:
    def __init__(self, casa: float, empate: float, visitante: float):
        self.casa = casa
        self.empate = empate
        self.visitante = visitante
    
    def dict(self):
        return {
            "casa": self.casa,
            "empate": self.empate,
            "visitante": self.visitante
        }

class Jogo:
    def __init__(self, id: int, casa: str, visitante: str, odds: Odds, 
                 campeonato: str, tempo: str, placar_casa: int = 0, 
                 placar_visitante: int = 0, data_jogo: str = "", 
                 hora_jogo: str = "", ao_vivo: bool = False):
        self.id = id
        self.casa = casa
        self.visitante = visitante
        self.odds = odds
        self.campeonato = campeonato
        self.tempo = tempo
        self.placar_casa = placar_casa
        self.placar_visitante = placar_visitante
        self.data_jogo = data_jogo
        self.hora_jogo = hora_jogo
        self.ao_vivo = ao_vivo
    
    def dict(self):
        return {
            "id": self.id,
            "casa": self.casa,
            "visitante": self.visitante,
            "odds": self.odds.dict(),
            "campeonato": self.campeonato,
            "tempo": self.tempo,
            "placar_casa": self.placar_casa,
            "placar_visitante": self.placar_visitante,
            "data_jogo": self.data_jogo,
            "hora_jogo": self.hora_jogo,
            "ao_vivo": self.ao_vivo
        }

# ========== PARTE 2: DADOS DOS JOGOS (MOCK) ==========

def get_jogos_mock():
    """Retorna dados dos jogos de hoje"""
    return [
        Jogo(
            id=1,
            casa="Palmeiras",
            visitante="Botafogo-RJ",
            odds=Odds(casa=2.10, empate=3.20, visitante=3.50),
            campeonato="Brasileirão Série A",
            tempo="91:32",
            placar_casa=2,
            placar_visitante=1,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=True
        ),
        Jogo(
            id=2,
            casa="Bahia",
            visitante="Bragantino",
            odds=Odds(casa=2.05, empate=3.30, visitante=3.60),
            campeonato="Brasileirão Série A",
            tempo="45:00",
            placar_casa=2,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=True
        ),
        Jogo(
            id=3,
            casa="Mirassol",
            visitante="Coritiba",
            odds=Odds(casa=2.15, empate=3.15, visitante=3.40),
            campeonato="Brasileirão Série B",
            tempo="45:00",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="19:00",
            ao_vivo=True
        ),
        Jogo(
            id=4,
            casa="Atlético-MG",
            visitante="São Paulo",
            odds=Odds(casa=2.08, empate=3.25, visitante=3.55),
            campeonato="Brasileirão Série A",
            tempo="50:05",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=True
        ),
        Jogo(
            id=5,
            casa="Athletico-PR",
            visitante="Cruzeiro",
            odds=Odds(casa=2.12, empate=3.18, visitante=3.48),
            campeonato="Brasileirão Série A",
            tempo="50:05",
            placar_casa=2,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=True
        ),
        Jogo(
            id=6,
            casa="Vasco da Gama",
            visitante="Fluminense",
            odds=Odds(casa=2.20, empate=3.10, visitante=3.30),
            campeonato="Brasileirão Série A",
            tempo="Prévio",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=False
        ),
        Jogo(
            id=7,
            casa="Santos",
            visitante="Internacional",
            odds=Odds(casa=2.18, empate=3.12, visitante=3.35),
            campeonato="Brasileirão Série A",
            tempo="Prévio",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="21:30",
            ao_vivo=False
        ),
        Jogo(
            id=8,
            casa="Jacuipense",
            visitante="Grêmio Novorizontino",
            odds=Odds(casa=2.30, empate=3.00, visitante=3.10),
            campeonato="Copa Betano do Brasil",
            tempo="45:00",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="20:00",
            ao_vivo=True
        ),
        Jogo(
            id=9,
            casa="Atlético-GO",
            visitante="Ponte Preta",
            odds=Odds(casa=2.25, empate=3.05, visitante=3.20),
            campeonato="Copa Betano do Brasil",
            tempo="45:00",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="19:00",
            ao_vivo=True
        ),
        Jogo(
            id=10,
            casa="CRB",
            visitante="Figueirense",
            odds=Odds(casa=2.22, empate=3.08, visitante=3.25),
            campeonato="Copa Betano do Brasil",
            tempo="0:00",
            placar_casa=0,
            placar_visitante=0,
            data_jogo="18/03/2026",
            hora_jogo="19:00",
            ao_vivo=True
        )
    ]

# ========== PARTE 3: FASTAPI (BACKEND) ==========

try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    
    app = FastAPI(title="Super Bot - Analisador de Apostas")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    cache = {"jogos": None, "timestamp": None}
    
    @app.get("/")
    async def root():
        return {
            "status": "online",
            "message": "🎯 SUPER BOT - Analisador de Apostas",
            "endpoints": {
                "jogos": "/api/jogos",
                "apostas": "/api/apostas/{estrategia}",
                "combinacoes": "/api/combinacoes/{num_jogos}",
                "docs": "/docs"
            }
        }
    
    @app.get("/api/jogos")
    async def get_jogos():
        jogos = get_jogos_mock()
        return {
            "jogos": [j.dict() for j in jogos],
            "total": len(jogos),
            "timestamp": datetime.now().isoformat()
        }
    
    @app.get("/api/apostas/{estrategia}")
    async def fazer_apostas(estrategia: str, valor: float = 10.0):
        jogos = get_jogos_mock()
        
        estrategias = {
            'melhor_odd': lambda j: max([('CASA', j.odds.casa), ('EMPATE', j.odds.empate), ('VISITANTE', j.odds.visitante)], key=lambda x: x[1])[0],
            'pior_odd': lambda j: min([('CASA', j.odds.casa), ('EMPATE', j.odds.empate), ('VISITANTE', j.odds.visitante)], key=lambda x: x[1])[0],
            'aleatorio': lambda j: random.choice(['CASA', 'EMPATE', 'VISITANTE']),
            'casa_sempre': lambda j: 'CASA',
            'visitante_sempre': lambda j: 'VISITANTE'
        }
        
        if estrategia not in estrategias:
            estrategia = 'aleatorio'
        
        apostas = []
        for jogo in jogos[:3]:
            tipo = estrategias[estrategia](jogo)
            odd = getattr(jogo.odds, tipo.lower())
            apostas.append({
                'jogo': f"{jogo.casa} vs {jogo.visitante}",
                'tipo': tipo,
                'odd': odd,
                'valor': valor,
                'retorno': round(valor * odd, 2)
            })
        
        return {
            "estrategia": estrategia,
            "total_apostas": len(apostas),
            "valor_total": len(apostas) * valor,
            "apostas": apostas
        }
    
    @app.get("/api/combinacoes/{num_jogos}")
    async def get_combinacoes(num_jogos: int = 2):
        jogos = get_jogos_mock()[:4]
        
        from itertools import combinations, product
        
        resultados = ['CASA', 'EMPATE', 'VISITANTE']
        combinacoes = []
        
        for combo_jogos in combinations(jogos, min(num_jogos, len(jogos))):
            for resultados_combo in product(resultados, repeat=len(combo_jogos)):
                odd_total = 1
                descricao = []
                
                for i, jogo in enumerate(combo_jogos):
                    odd = getattr(jogo.odds, resultados_combo[i].lower())
                    odd_total *= odd
                    descricao.append(f"{jogo.casa} x {jogo.visitante}: {resultados_combo[i]} ({odd})")
                
                combinacoes.append({
                    'odd_total': round(odd_total, 2),
                    'descricao': descricao
                })
        
        return {
            "total": len(combinacoes),
            "combinacoes": combinacoes[:10]
        }

except ImportError:
    print("FastAPI não instalado. O servidor não iniciará em modo API.")
    app = None

# ========== PARTE 4: FUNÇÕES DO MENU ==========

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def verificar_porta(porta):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    resultado = sock.connect_ex(('localhost', porta))
    sock.close()
    return resultado == 0

def opcao_1():
    """Inicia backend + frontend + navegador"""
    print("\n🚀 INICIANDO SERVIÇOS...")
    
    # Inicia frontend
    frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
    if os.path.exists(frontend_dir):
        subprocess.Popen(
            [sys.executable, "-m", "http.server", "5500"],
            cwd=frontend_dir,
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
        )
        print("✅ Frontend iniciado na porta 5500")
        time.sleep(2)
    
    # Abre navegador
    webbrowser.open("http://localhost:5500")
    print("✅ Navegador aberto!")

def opcao_2():
    """Ver jogos disponíveis"""
    print("\n📊 JOGOS DISPONÍVEIS:\n")
    jogos = get_jogos_mock()
    for jogo in jogos:
        status = "🔴 AO VIVO" if jogo.ao_vivo else "⏳ PRÉVIO"
        print(f"⚽ {jogo.casa} vs {jogo.visitante} - {status}")
        print(f"   Odds: C{jogo.odds.casa} E{jogo.odds.empate} V{jogo.odds.visitante}")
        print(f"   {jogo.campeonato} - {jogo.tempo}\n")

def opcao_3():
    """Fazer apostas automáticas"""
    print("\n🤖 APOSTAS AUTOMÁTICAS\n")
    print("Estratégias:")
    print("1 - Melhor odd (maior retorno)")
    print("2 - Pior odd (mais provável)")
    print("3 - Aleatório")
    print("4 - Sempre Casa")
    print("5 - Sempre Visitante")
    
    est_opcao = input("\n👉 Escolha a estratégia: ")
    estrategias = {
        '1': 'melhor_odd', '2': 'pior_odd', '3': 'aleatorio',
        '4': 'casa_sempre', '5': 'visitante_sempre'
    }
    estrategia = estrategias.get(est_opcao, 'aleatorio')
    
    try:
        valor = float(input("💰 Valor por aposta (R$ 10): ") or "10")
    except:
        valor = 10.0
    
    print(f"\n✅ Apostas com estratégia: {estrategia}")
    print("-" * 40)
    
    jogos = get_jogos_mock()[:5]
    total_gasto = 0
    total_retorno = 0
    
    for jogo in jogos:
        if estrategia == 'melhor_odd':
            tipo = max([('CASA', jogo.odds.casa), ('EMPATE', jogo.odds.empate), ('VISITANTE', jogo.odds.visitante)], key=lambda x: x[1])[0]
        elif estrategia == 'pior_odd':
            tipo = min([('CASA', jogo.odds.casa), ('EMPATE', jogo.odds.empate), ('VISITANTE', jogo.odds.visitante)], key=lambda x: x[1])[0]
        elif estrategia == 'casa_sempre':
            tipo = 'CASA'
        elif estrategia == 'visitante_sempre':
            tipo = 'VISITANTE'
        else:
            tipo = random.choice(['CASA', 'EMPATE', 'VISITANTE'])
        
        odd = getattr(jogo.odds, tipo.lower())
        retorno = valor * odd
        total_gasto += valor
        total_retorno += retorno
        
        print(f"⚽ {jogo.casa} vs {jogo.visitante}")
        print(f"   {tipo} @ {odd} = R$ {retorno:.2f}\n")
    
    print(f"💰 Total gasto: R$ {total_gasto:.2f}")
    print(f"💰 Retorno potencial: R$ {total_retorno:.2f}")
    print(f"📈 Lucro potencial: R$ {total_retorno - total_gasto:.2f}")

def opcao_4():
    """Criar bilhetes combinados"""
    print("\n🎲 BILHETES COMBINADOS\n")
    
    try:
        num = int(input("Número de jogos por bilhete (2-3): ") or "2")
        num = max(2, min(3, num))
        
        from itertools import combinations, product
        
        jogos = get_jogos_mock()[:4]
        resultados = ['CASA', 'EMPATE', 'VISITANTE']
        
        count = 0
        valor_aposta = float(input("💰 Valor por bilhete (R$ 5): ") or "5")
        
        print(f"\nGerando combinações com {num} jogos...\n")
        
        for combo_jogos in combinations(jogos, num):
            for resultados_combo in product(resultados, repeat=num):
                odd_total = 1
                print(f"🎫 Bilhete #{count + 1}:")
                for i, jogo in enumerate(combo_jogos):
                    odd = getattr(jogo.odds, resultados_combo[i].lower())
                    odd_total *= odd
                    print(f"   {jogo.casa} x {jogo.visitante}: {resultados_combo[i]} ({odd})")
                retorno = valor_aposta * odd_total
                print(f"   Odd total: {odd_total:.2f}")
                print(f"   Retorno: R$ {retorno:.2f}\n")
                count += 1
                if count >= 10:
                    break
            if count >= 10:
                break
        
        print(f"📊 Total de combinações: {count}")
        
    except Exception as e:
        print(f"Erro: {e}")

def opcao_5():
    """Ver status dos serviços"""
    print("\n📊 STATUS DOS SERVIÇOS\n")
    
    if verificar_porta(8000):
        print("✅ BACKEND: Online (porta 8000)")
        print("   📍 http://localhost:8000")
        print("   📍 http://localhost:8000/docs (documentação)")
    else:
        print("❌ BACKEND: Offline")
    
    if verificar_porta(5500):
        print("\n✅ FRONTEND: Online (porta 5500)")
        print("   📍 http://localhost:5500")
    else:
        print("\n❌ FRONTEND: Offline")

def opcao_6():
    """Parar todos os serviços"""
    print("\n🛑 Parando todos os serviços...")
    if os.name == 'nt':
        os.system("taskkill /F /IM python.exe >nul 2>&1")
        os.system("taskkill /F /IM chrome.exe >nul 2>&1")
    print("✅ Serviços parados!")

# ========== PARTE 5: ROBÔ DE AUTOMAÇÃO DA BETANO ==========

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    
    class RoboBetano:
        def __init__(self, headless=False):
            self.driver = None
            self.headless = headless
            self.url_base = "https://www.betano.com.br"
            
        def iniciar_navegador(self):
            print("🚀 Iniciando navegador...")
            
            options = Options()
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            options.add_argument("--disable-notifications")
            
            if self.headless:
                options.add_argument("--headless=new")
            
            self.driver = webdriver.Chrome(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.maximize_window()
            
            print("✅ Navegador iniciado!")
            return True
        
        def acessar_betano(self):
            try:
                print("🌐 Acessando Betano...")
                self.driver.get(self.url_base)
                time.sleep(3)
                
                try:
                    cookie_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Aceitar')]")
                    cookie_btn.click()
                    print("🍪 Popup de cookies fechado")
                    time.sleep(1)
                except:
                    pass
                
                return True
            except Exception as e:
                print(f"❌ Erro ao acessar: {e}")
                return False
        
        def navegar_para_futebol(self):
            try:
                print("⚽ Navegando para futebol brasileiro...")
                
                try:
                    self.driver.get(f"{self.url_base}/sport/futebol/brasil")
                    time.sleep(3)
                except:
                    menu_futebol = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Futebol')]"))
                    )
                    menu_futebol.click()
                    time.sleep(2)
                
                for _ in range(3):
                    self.driver.execute_script("window.scrollBy(0, 500)")
                    time.sleep(1)
                
                print("✅ Página de futebol carregada!")
                return True
                
            except Exception as e:
                print(f"❌ Erro ao navegar: {e}")
                return False
        
        def analisar_jogos_da_pagina(self):
            jogos_encontrados = []
            
            try:
                print("🔍 Analisando jogos da página...")
                time.sleep(2)
                
                seletores = [
                    "div[class*='event']",
                    "div[class*='match']",
                    "div[class*='fixture']",
                    ".events-list__event",
                    ".sports-event",
                    ".event-card"
                ]
                
                elementos_jogos = []
                for seletor in seletores:
                    elementos = self.driver.find_elements(By.CSS_SELECTOR, seletor)
                    if elementos:
                        print(f"✅ Encontrados {len(elementos)} jogos com seletor: {seletor}")
                        elementos_jogos = elementos
                        break
                
                if not elementos_jogos:
                    print("⚠️ Nenhum jogo encontrado com os seletores padrão")
                    return []
                
                for i, elemento in enumerate(elementos_jogos[:15]):
                    try:
                        texto = elemento.text
                        linhas = texto.split('\n')
                        
                        times = []
                        for linha in linhas:
                            if linha and not any(x in linha.lower() for x in ['odd', 'aposta', 'r$', '1', '2', 'x']):
                                if len(linha) > 2:
                                    times.append(linha)
                                    if len(times) == 2:
                                        break
                        
                        if len(times) < 2:
                            continue
                        
                        odds = []
                        for linha in linhas:
                            if '.' in linha and len(linha.split('.')) == 2:
                                try:
                                    odd = float(linha.replace(',', '.'))
                                    odds.append(odd)
                                except:
                                    pass
                        
                        if len(odds) >= 3:
                            jogo = {
                                'id': i + 1,
                                'casa': times[0].strip(),
                                'visitante': times[1].strip(),
                                'odds': {
                                    'casa': odds[0],
                                    'empate': odds[1],
                                    'visitante': odds[2]
                                }
                            }
                            jogos_encontrados.append(jogo)
                            
                            print(f"\n⚽ Jogo {i+1}: {jogo['casa']} vs {jogo['visitante']}")
                            print(f"   Odds: C{jogo['odds']['casa']} E{jogo['odds']['empate']} V{jogo['odds']['visitante']}")
                            
                    except Exception as e:
                        continue
                
                print(f"\n📊 Total: {len(jogos_encontrados)} jogos encontrados")
                return jogos_encontrados
                
            except Exception as e:
                print(f"❌ Erro na análise: {e}")
                return []
        
        def analisar_estatisticas(self, jogos):
            if not jogos:
                return
            
            print("\n📊 ANÁLISE DE MERCADO")
            print("-" * 40)
            
            soma_casa = sum(j['odds']['casa'] for j in jogos)
            soma_empate = sum(j['odds']['empate'] for j in jogos)
            soma_visitante = sum(j['odds']['visitante'] for j in jogos)
            
            media_casa = soma_casa / len(jogos)
            media_empate = soma_empate / len(jogos)
            media_visitante = soma_visitante / len(jogos)
            
            print(f"📈 Média das odds:")
            print(f"   Casa: {media_casa:.2f}")
            print(f"   Empate: {media_empate:.2f}")
            print(f"   Visitante: {media_visitante:.2f}")
            
            melhor_casa = max(jogos, key=lambda j: j['odds']['casa'])
            melhor_empate = max(jogos, key=lambda j: j['odds']['empate'])
            melhor_visitante = max(jogos, key=lambda j: j['odds']['visitante'])
            
            print(f"\n🏆 Melhores odds:")
            print(f"   Casa: {melhor_casa['odds']['casa']} ({melhor_casa['casa']} vs {melhor_casa['visitante']})")
            print(f"   Empate: {melhor_empate['odds']['empate']} ({melhor_empate['casa']} vs {melhor_empate['visitante']})")
            print(f"   Visitante: {melhor_visitante['odds']['visitante']} ({melhor_visitante['casa']} vs {melhor_visitante['visitante']})")
        
        def fechar(self):
            if self.driver:
                self.driver.quit()
                print("👋 Navegador fechado")

except ImportError:
    print("Selenium não instalado. A opção 8 não estará disponível.")
    class RoboBetano:
        def __init__(self, headless=False): pass
        def iniciar_navegador(self): return False
        def acessar_betano(self): return False
        def navegar_para_futebol(self): return False
        def analisar_jogos_da_pagina(self): return []
        def analisar_estatisticas(self, jogos): pass
        def fechar(self): pass

def opcao_8_analisar_betano():
    """Opção para analisar a Betano ao vivo"""
    print("\n🤖 ROBÔ ANALISANDO BETANO AO VIVO\n")
    
    try:
        from selenium import webdriver
    except ImportError:
        print("❌ Selenium não instalado!")
        print("Instale com: pip install selenium webdriver-manager")
        input("\nPressione Enter para continuar...")
        return
    
    ver_navegador = input("Mostrar navegador? (s/N): ").lower() == 's'
    
    robo = RoboBetano(headless=not ver_navegador)
    
    try:
        if not robo.iniciar_navegador():
            return
        
        if not robo.acessar_betano():
            robo.fechar()
            return
        
        if not robo.navegar_para_futebol():
            robo.fechar()
            return
        
        jogos = robo.analisar_jogos_da_pagina()
        
        if jogos:
            robo.analisar_estatisticas(jogos)
            
            salvar = input("\nSalvar jogos em arquivo? (s/N): ").lower() == 's'
            if salvar:
                with open('jogos_betano.json', 'w', encoding='utf-8') as f:
                    json.dump(jogos, f, indent=2, ensure_ascii=False)
                print("✅ Jogos salvos em 'jogos_betano.json'")
        else:
            print("\n❌ Nenhum jogo encontrado")
        
        input("\nPressione Enter para fechar o navegador...")
        
    finally:
        robo.fechar()
    
    input("Pressione Enter para continuar...")

# ========== PARTE 6: MENU PRINCIPAL ==========

def mostrar_menu():
    print("""
╔════════════════════════════════════════════════════╗
║      🎯 SUPER BOT - APOSTAS AUTOMÁTICAS           ║
╠════════════════════════════════════════════════════╣
║                                                    ║
║  [1] INICIAR BACKEND + FRONTEND + NAVEGADOR       ║
║  [2] VER JOGOS DISPONÍVEIS                         ║
║  [3] FAZER APOSTAS AUTOMÁTICAS                     ║
║  [4] CRIAR BILHETES COMBINADOS                     ║
║  [5] VER STATUS DOS SERVIÇOS                       ║
║  [6] PARAR TODOS OS SERVIÇOS                       ║
║  [7] SAIR                                          ║
║  [8] ANALISAR BETANO AO VIVO 🔥                    ║
║                                                    ║
╚════════════════════════════════════════════════════╝
""")

def main():
    """Função principal"""
    while True:
        limpar_tela()
        mostrar_menu()
        
        opcao = input("👉 Escolha uma opção (1-8): ")
        
        if opcao == '1':
            opcao_1()
        elif opcao == '2':
            opcao_2()
        elif opcao == '3':
            opcao_3()
        elif opcao == '4':
            opcao_4()
        elif opcao == '5':
            opcao_5()
        elif opcao == '6':
            opcao_6()
        elif opcao == '7':
            print("\n👋 Encerrando SUPER BOT...")
            opcao_6()
            break
        elif opcao == '8':
            opcao_8_analisar_betano()
        else:
            print("❌ Opção inválida!")
            time.sleep(2)
        
        input("\nPressione Enter para continuar...")

# ========== EXECUÇÃO PRINCIPAL ==========

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--server":
        if app:
            import uvicorn
            print("🚀 Iniciando servidor FastAPI na porta 8000...")
            uvicorn.run(app, host="0.0.0.0", port=8000)
    else:
        main()