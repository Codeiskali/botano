// Estado global
let jogos = [];
let jogosFiltrados = [];
let filtroAtual = 'todos';

// Elementos DOM
const apiDot = document.getElementById('api-dot');
const apiText = document.getElementById('api-text');
const lastUpdate = document.getElementById('last-update');
const jogosLista = document.getElementById('jogos-lista');
const valorMinimo = document.getElementById('valor-minimo');
const btnCalcular = document.getElementById('btn-calcular');
const btnNovaAnalise = document.getElementById('btn-nova-analise');
const loading = document.getElementById('loading');
const resultado = document.getElementById('resultado');
const selectionInfo = document.getElementById('selection-info');
const jogosSelecionados = document.getElementById('jogos-selecionados');
const combinacoesInfo = document.getElementById('combinacoes-info');

// Elementos de resultado
const totalJogos = document.getElementById('total-jogos');
const totalCombinacoes = document.getElementById('total-combinacoes');
const valorTotal = document.getElementById('valor-total');
const combinacoesLista = document.getElementById('combinacoes-lista');

// Contadores
const qtdTodos = document.getElementById('qtd-todos');
const qtdHoje = document.getElementById('qtd-hoje');
const qtdPrevio = document.getElementById('qtd-previo');

// ===== FUNÇÕES PRINCIPAIS =====

async function carregarJogos() {
    try {
        apiDot.className = 'dot';
        apiText.textContent = 'Conectando à API...';
        
        const response = await fetch('http://localhost:8000/api/jogos/hoje');
        
        if (!response.ok) {
            throw new Error('API não disponível');
        }
        
        const data = await response.json();
        jogos = data.jogos;
        
        apiDot.className = 'dot active';
        apiText.textContent = '✅ Conectado à Betano';
        lastUpdate.textContent = `Atualizado: ${new Date().toLocaleTimeString()}`;
        
    } catch (error) {
        console.log('Usando dados mock:', error);
        apiDot.className = 'dot error';
        apiText.textContent = '⚠️ Usando dados de exemplo';
        
        const mockResponse = await fetch('http://localhost:8000/api/jogos/mock');
        const mockData = await mockResponse.json();
        jogos = mockData.jogos;
    }
    
    atualizarContadores();
    aplicarFiltro();
}

function atualizarContadores() {
    const aoVivo = jogos.filter(j => j.ao_vivo).length;
    const previo = jogos.filter(j => !j.ao_vivo).length;
    
    qtdTodos.textContent = jogos.length;
    qtdHoje.textContent = aoVivo;
    qtdPrevio.textContent = previo;
}

function aplicarFiltro() {
    switch(filtroAtual) {
        case 'hoje':
            jogosFiltrados = jogos.filter(j => j.ao_vivo);
            break;
        case 'previo':
            jogosFiltrados = jogos.filter(j => !j.ao_vivo);
            break;
        default:
            jogosFiltrados = [...jogos];
    }
    
    renderizarJogos();
}

function renderizarJogos() {
    jogosLista.innerHTML = '';
    
    jogosFiltrados.forEach(jogo => {
        const tr = document.createElement('tr');
        
        const statusClass = jogo.ao_vivo ? 'status-ao-vivo' : 'status-previo';
        const statusText = jogo.ao_vivo ? `🔴 ${jogo.tempo}` : '⏳ Prévio';
        
        tr.innerHTML = `
            <td class="checkbox-cell">
                <input type="checkbox" class="jogo-checkbox" data-id="${jogo.id}">
            </td>
            <td>
                <span class="status-badge ${statusClass}">${statusText}</span>
                <div style="font-size: 10px; color: #666;">${jogo.campeonato}</div>
            </td>
            <td class="time-cell">${jogo.casa}</td>
            <td class="odds-cell"><span class="odds-value odds-casa">${jogo.odds.casa}</span></td>
            <td class="odds-cell"><span class="odds-value odds-empate">${jogo.odds.empate}</span></td>
            <td class="odds-cell"><span class="odds-value odds-visitante">${jogo.odds.visitante}</span></td>
            <td class="time-cell">${jogo.visitante}</td>
        `;
        
        jogosLista.appendChild(tr);
    });
    
    // Adiciona eventos aos checkboxes
    document.querySelectorAll('.jogo-checkbox').forEach(cb => {
        cb.addEventListener('change', atualizarInfoSelecao);
    });
    
    atualizarInfoSelecao();
}

function atualizarInfoSelecao() {
    const checkboxes = document.querySelectorAll('.jogo-checkbox:checked');
    const selecionados = checkboxes.length;
    
    jogosSelecionados.textContent = `${selecionados} jogos selecionados`;
    
    if (selecionados === 0) {
        combinacoesInfo.textContent = '0 combinações';
    } else {
        const combinacoes = Math.pow(3, selecionados);
        combinacoesInfo.textContent = `${combinacoes} combinações`;
    }
}

function gerarCombinacoes(jogosSelecionados) {
    const resultados = ['CASA', 'EMPATE', 'VISITANTE'];
    const combinacoes = [];
    const total = Math.pow(3, jogosSelecionados.length);
    
    for (let i = 0; i < total; i++) {
        const combinacao = [];
        let numero = i;
        
        for (let j = 0; j < jogosSelecionados.length; j++) {
            const resto = numero % 3;
            const jogo = jogosSelecionados[j];
            
            let odd;
            switch(resto) {
                case 0: odd = jogo.odds.casa; break;
                case 1: odd = jogo.odds.empate; break;
                case 2: odd = jogo.odds.visitante; break;
            }
            
            combinacao.push({
                jogo: jogo,
                resultado: resultados[resto],
                odd: odd
            });
            
            numero = Math.floor(numero / 3);
        }
        
        combinacoes.push(combinacao);
    }
    
    return combinacoes;
}

function renderizarCombinacoes(combinacoes, valor) {
    combinacoesLista.innerHTML = '';
    
    combinacoes.forEach((comb, index) => {
        let oddTotal = 1;
        comb.forEach(item => oddTotal *= item.odd);
        const retorno = (valor * oddTotal).toFixed(2);
        
        const div = document.createElement('div');
        div.className = 'combinacao-item';
        
        let html = `
            <div class="combinacao-header">
                <span>#${index + 1}</span>
                <span>Odd: ${oddTotal.toFixed(2)}</span>
            </div>
        `;
        
        comb.forEach(item => {
            let resultadoClass = '';
            let resultadoText = '';
            let simbolo = '';
            
            switch(item.resultado) {
                case 'CASA':
                    resultadoClass = 'resultado-casa';
                    resultadoText = 'Casa';
                    simbolo = '🏠';
                    break;
                case 'EMPATE':
                    resultadoClass = 'resultado-empate';
                    resultadoText = 'Empate';
                    simbolo = '🤝';
                    break;
                case 'VISITANTE':
                    resultadoClass = 'resultado-visitante';
                    resultadoText = 'Visitante';
                    simbolo = '✈️';
                    break;
            }
            
            html += `
                <div class="combinacao-jogos">
                    <span>${item.jogo.casa}</span>
                    <span class="resultado-simbolo ${resultadoClass}">${simbolo}</span>
                    <span class="odd-valor">${item.odd}</span>
                    <span>${item.jogo.visitante}</span>
                </div>
            `;
        });
        
        html += `
            <div style="text-align: right; margin-top: 8px; color: #FFA500;">
                R$ ${retorno}
            </div>
        `;
        
        div.innerHTML = html;
        combinacoesLista.appendChild(div);
    });
}

// ===== EVENT HANDLERS =====

function calcularApostas() {
    const checkboxes = document.querySelectorAll('.jogo-checkbox:checked');
    const idsSelecionados = Array.from(checkboxes).map(cb => parseInt(cb.dataset.id));
    const jogosSelecionados = jogos.filter(j => idsSelecionados.includes(j.id));
    
    if (jogosSelecionados.length === 0) {
        alert('Selecione pelo menos 1 jogo');
        return;
    }
    
    loading.style.display = 'block';
    btnCalcular.disabled = true;
    
    setTimeout(() => {
        const valor = parseFloat(valorMinimo.value) || 10;
        const combinacoes = gerarCombinacoes(jogosSelecionados);
        const valorTotalApostas = combinacoes.length * valor;
        
        totalJogos.textContent = jogosSelecionados.length;
        totalCombinacoes.textContent = combinacoes.length;
        valorTotal.textContent = `R$ ${valorTotalApostas.toFixed(2)}`;
        
        renderizarCombinacoes(combinacoes, valor);
        
        loading.style.display = 'none';
        resultado.classList.add('visible');
        btnCalcular.disabled = false;
        
        resultado.scrollIntoView({ behavior: 'smooth' });
    }, 500);
}

function resetarAnalise() {
    document.querySelectorAll('.jogo-checkbox').forEach(cb => {
        cb.checked = false;
    });
    
    resultado.classList.remove('visible');
    atualizarInfoSelecao();
}

// ===== INICIALIZAÇÃO =====

// Event listeners dos filtros
document.querySelectorAll('.data-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.data-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        filtroAtual = btn.dataset.filtro;
        aplicarFiltro();
    });
});

btnCalcular.addEventListener('click', calcularApostas);
btnNovaAnalise.addEventListener('click', resetarAnalise);

valorMinimo.addEventListener('input', function() {
    let valor = parseFloat(this.value);
    if (valor < 0.5) this.value = 0.5;
    if (valor > 1000) this.value = 1000;
});

// Inicia o app
carregarJogos();

// Atualiza a cada 30 segundos
setInterval(carregarJogos, 30000);