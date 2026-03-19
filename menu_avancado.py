import os
import sys
import time
import webbrowser
from automacao_betano import GerenciadorAutomacao

# Caminho do Python
PYTHON_PATH = r"C:\Users\Yocelin\AppData\Local\Python\pythoncore-3.14-64\python.exe"

class Cores:
    VERDE = '\033[92m'
    AMARELO = '\033[93m'
    VERMELHO = '\033[91m'
    AZUL = '\033[94m'
    MAGENTA = '\033[95m'
    CIANO = '\033[96m'
    RESET = '\033[0m'

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_banner():
    banner = f"""
{Cores.CIANO}╔════════════════════════════════════════════════════════════╗
║     🎯 ANALISADOR DE APOSTAS - MODO AUTOMAÇÃO COMPLETO    ║
╠════════════════════════════════════════════════════════════╣
║                                                              ║
║  {Cores.AMARELO}[1]{Cores.CIANO} INICIAR AUTOMAÇÃO (Abrir Betano)              {Cores.CIANO}║
║  {Cores.AMARELO}[2]{Cores.CIANO} COLETAR JOGOS DA PÁGINA                        {Cores.CIANO}║
║  {Cores.AMARELO}[3]{Cores.CIANO} APOSTA ÚNICA MANUAL                             {Cores.CIANO}║
║  {Cores.AMARELO}[4]{Cores.CIANO} APOSTA AUTOMÁTICA (Estratégia)                  {Cores.CIANO}║
║  {Cores.AMARELO}[5]{Cores.CIANO} CRIAR BILHETES COMBINADOS                       {Cores.CIANO}║
║  {Cores.AMARELO}[6]{Cores.CIANO} VER JOGOS COLETADOS                             {Cores.CIANO}║
║  {Cores.AMARELO}[7]{Cores.CIANO} CONFIGURAR ESTRATÉGIA                           {Cores.CIANO}║
║  {Cores.AMARELO}[8]{Cores.CIANO} FAZER LOGIN (se necessário)                     {Cores.CIANO}║
║  {Cores.AMARELO}[9]{Cores.CIANO} FECHAR NAVEGADOR                                {Cores.CIANO}║
║  {Cores.AMARELO}[0]{Cores.CIANO} SAIR                                            {Cores.CIANO}║
║                                                              ║
╚════════════════════════════════════════════════════════════╝{Cores.RESET}
"""
    print(banner)

class MenuAutomacao:
    def __init__(self):
        self.automacao = GerenciadorAutomacao()
        self.estrategia_atual = 'aleatorio'
        self.valor_aposta = 10.0
        
    def iniciar(self):
        while True:
            limpar_tela()
            mostrar_banner()
            
            print(f"{Cores.AZUL}📊 Configuração atual:{Cores.RESET}")
            print(f"   Estratégia: {self.estrategia_atual}")
            print(f"   Valor/aposta: R$ {self.valor_aposta}")
            print(f"   Jogos coletados: {len(self.automacao.jogos_coletados)}")
            print()
            
            opcao = input(f"{Cores.VERDE}👉 Escolha uma opção: {Cores.RESET}")
            
            if opcao == '1':
                self.iniciar_automacao()
            elif opcao == '2':
                self.coletar_jogos()
            elif opcao == '3':
                self.aposta_unica()
            elif opcao == '4':
                self.aposta_automatica()
            elif opcao == '5':
                self.criar_combinacoes()
            elif opcao == '6':
                self.ver_jogos()
            elif opcao == '7':
                self.configurar_estrategia()
            elif opcao == '8':
                self.fazer_login()
            elif opcao == '9':
                self.fechar_navegador()
            elif opcao == '0':
                print(f"{Cores.AMARELO}👋 Encerrando...{Cores.RESET}")
                self.fechar_navegador()
                break
    
    def iniciar_automacao(self):
        print(f"{Cores.VERDE}🚀 Iniciando automação...{Cores.RESET}")
        headless = input("Rodar em modo invisível? (s/N): ").lower() == 's'
        
        if self.automacao.iniciar(headless=headless):
            print(f"{Cores.VERDE}✅ Automação iniciada!{Cores.RESET}")
        else:
            print(f"{Cores.VERMELHO}❌ Falha ao iniciar{cores.RESET}")
        
        input("Pressione Enter para continuar...")
    
    def coletar_jogos(self):
        print(f"{Cores.AZUL}🔍 Coletando jogos da página...{Cores.RESET}")
        jogos = self.automacao.coletar_jogos()
        print(f"{Cores.VERDE}✅ {len(jogos)} jogos coletados!{Cores.RESET}")
        input("Pressione Enter para continuar...")
    
    def aposta_unica(self):
        if not self.automacao.jogos_coletados:
            print(f"{Cores.VERMELHO}❌ Colete os jogos primeiro!{Cores.RESET}")
            input("Pressione Enter...")
            return
        
        self.ver_jogos()
        try:
            idx = int(input("Número do jogo: ")) - 1
            if 0 <= idx < len(self.automacao.jogos_coletados):
                jogo = self.automacao.jogos_coletados[idx]
                print(f"\nOpções:")
                print(f"1 - Casa ({jogo['odds']['casa']})")
                print(f"2 - Empate ({jogo['odds']['empate']})")
                print(f"3 - Visitante ({jogo['odds']['visitante']})")
                
                tipo = input("Escolha (1-3): ")
                tipos = {'1': 'CASA', '2': 'EMPATE', '3': 'VISITANTE'}
                
                if tipo in tipos:
                    valor = float(input(f"Valor da aposta (R$): ") or self.valor_aposta)
                    
                    if self.automacao.automacao.criar_aposta(jogo, tipos[tipo], valor):
                        print(f"{Cores.VERDE}✅ Aposta realizada!{Cores.RESET}")
                    else:
                        print(f"{Cores.VERMELHO}❌ Falha na aposta{cores.RESET}")
        except Exception as e:
            print(f"{Cores.VERMELHO}❌ Erro: {e}{Cores.RESET}")
        
        input("Pressione Enter...")
    
    def aposta_automatica(self):
        if not self.automacao.jogos_coletados:
            print(f"{Cores.VERMELHO}❌ Colete os jogos primeiro!{Cores.RESET}")
            input("Pressione Enter...")
            return
        
        num_jogos = input(f"Número de jogos para apostar (Enter para todos): ")
        num_jogos = int(num_jogos) if num_jogos else None
        
        print(f"{Cores.AZUL}🎯 Apostando com estratégia: {self.estrategia_atual}{Cores.RESET}")
        apostas = self.automacao.apostar_estrategia(
            self.estrategia_atual, 
            self.valor_aposta,
            num_jogos
        )
        
        print(f"{Cores.VERDE}✅ {len(apostas)} apostas realizadas!{Cores.RESET}")
        for a in apostas:
            print(f"   {a['jogo']} - {a['tipo']} @ {a['odd']} - R$ {a['valor']}")
        
        input("Pressione Enter...")
    
    def criar_combinacoes(self):
        if not self.automacao.jogos_coletados:
            print(f"{Cores.VERMELHO}❌ Colete os jogos primeiro!{Cores.RESET}")
            input("Pressione Enter...")
            return
        
        num_jogos = int(input("Número de jogos por bilhete (2-4): ") or "2")
        combinacoes = self.automacao.criar_bilhetes_combinados(num_jogos)
        
        print(f"{Cores.AZUL}📋 {len(combinacoes)} combinações possíveis:{Cores.RESET}")
        for i, combo in enumerate(combinacoes[:10]):  # Mostra só as primeiras 10
            print(f"\n{i+1}. Odd total: {combo['odd_total']}")
            for desc in combo['descricao']:
                print(f"   {desc}")
        
        input("Pressione Enter...")
    
    def ver_jogos(self):
        if not self.automacao.jogos_coletados:
            print(f"{Cores.VERMELHO}❌ Nenhum jogo coletado{cores.RESET}")
        else:
            print(f"{Cores.AZUL}📊 Jogos disponíveis:{Cores.RESET}")
            for i, jogo in enumerate(self.automacao.jogos_coletados[:10]):  # Mostra 10
                print(f"{i+1}. {jogo['casa']} vs {jogo['visitante']}")
                print(f"   Odds: C{['odds']['casa']} E{['odds']['empate']} V{['odds']['visitante']}")
        
        input("Pressione Enter...")
    
    def configurar_estrategia(self):
        print(f"\n{Cores.AZUL}Estratégias disponíveis:{Cores.RESET}")
        print("1 - aleatorio (sorteio)")
        print("2 - melhor_odd (maior retorno)")
        print("3 - pior_odd (mais provável)")
        print("4 - casa_sempre")
        print("5 - visitante_sempre")
        print("6 - empate_sempre")
        
        opcao = input("Escolha: ")
        estrategias = {
            '1': 'aleatorio',
            '2': 'melhor_odd',
            '3': 'pior_odd',
            '4': 'casa_sempre',
            '5': 'visitante_sempre',
            '6': 'empate_sempre'
        }
        
        if opcao in estrategias:
            self.estrategia_atual = estrategias[opcao]
        
        self.valor_aposta = float(input(f"Valor por aposta (R$): ") or self.valor_aposta)
        print(f"{Cores.VERDE}✅ Configurações salvas!{Cores.RESET}")
        input("Pressione Enter...")
    
    def fazer_login(self):
        email = input("Email: ")
        senha = input("Senha: ")
        if self.automacao.automacao and self.automacao.automacao.driver:
            self.automacao.automacao.fazer_login(email, senha)
        input("Pressione Enter...")
    
    def fechar_navegador(self):
        self.automacao.fechar()
        print(f"{Cores.VERDE}✅ Navegador fechado{cores.RESET}")
        input("Pressione Enter...")

if __name__ == "__main__":
    menu = MenuAutomacao()
    menu.iniciar()