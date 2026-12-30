// API Base
const API_BASE = `${window.location.origin}/api`;

// Estado da aplicação
let appState = {
    usuario: null,
    registrosDia: [],
    historico: [],
    usuarios: []
};

// ============================================
// INICIALIZAÇÃO
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    checkSession();
    setupEventListeners();
    updateHora();
    setInterval(updateHora, 1000);
});

// ============================================
// AUTENTICAÇÃO
// ============================================

function checkSession() {
    // Sempre abre na tela de login: não restaura sessão anterior
    localStorage.removeItem('usuarioId');
    goToLoginScreen();
}

document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const email = document.getElementById('email').value;
    const senha = document.getElementById('senha').value;

    try {
        const res = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, senha })
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.erro, 'error');
            return;
        }

        appState.usuario = data.usuario;
        localStorage.setItem('usuarioId', data.usuario.id);
        
        showToast('Login realizado com sucesso!', 'success');
        goToMainScreen();
        loadRegistrosDia();

    } catch (err) {
        console.error(err);
        showToast('Erro ao fazer login', 'error');
    }
});

function logout() {
    localStorage.removeItem('usuarioId');
    appState.usuario = null;
    goToLoginScreen();
    document.getElementById('login-form').reset();
}

document.getElementById('logout-btn').addEventListener('click', logout);

// ============================================
// NAVEGAÇÃO ENTRE TELAS
// ============================================

function goToLoginScreen() {
    document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
    document.getElementById('login-screen').classList.add('active');
}

function goToMainScreen() {
    document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
    document.getElementById('main-screen').classList.add('active');
    updateUserInfo();
}

// Setup das abas
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));

        if (tab === 'dia') {
            document.getElementById('main-screen').classList.add('active');
        } else if (tab === 'historico') {
            document.getElementById('historico-screen').classList.add('active');
            loadHistorico();
        } else if (tab === 'relatorio') {
            document.getElementById('relatorio-screen').classList.add('active');
            loadRelatorioForm();
        } else if (tab === 'lancamentos') {
            document.getElementById('lancamentos-screen').classList.add('active');
            loadLancamentos();
        } else if (tab === 'admin') {
            document.getElementById('admin-screen').classList.add('active');
            loadUsuarios();
            loadConfig();
        }
    });
});

// Botões voltar
document.querySelectorAll('.btn-back').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
        document.getElementById('main-screen').classList.add('active');
        document.querySelector('.nav-btn.active').classList.remove('active');
        document.querySelector('.nav-btn[data-tab="dia"]').classList.add('active');
    });
});

// ============================================
// REGISTROS DE PONTO
// ============================================

const TIPOS = ['entrada', 'saida'];
const TIPOS_INFO = {
    entrada: { rotulo: '➜ Entrada', botao: 'btn-entrada' },
    saida: { rotulo: '← Saída', botao: 'btn-saida' }
};

// Almoço fixo e automático (deve coincidir com o servidor)
const ALMOCO_INICIO = [11, 0, 0];
const ALMOCO_FIM = [12, 0, 0];

// Safari/iOS não interpreta "AAAA-MM-DD HH:MM:SS"
function parseDataHora(str) {
    return new Date(str.replace(' ', 'T'));
}

document.querySelectorAll('.acoes .btn').forEach(btn => {
    btn.addEventListener('click', () => registrarPonto(btn.dataset.tipo));
});

async function registrarPonto(tipo) {
    if (!appState.usuario) return;

    try {
        const res = await fetch(`${API_BASE}/registros/registrar`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                usuario_id: appState.usuario.id,
                tipo: tipo
            })
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.erro, 'error');
            return;
        }

        showToast(data.mensagem, 'success');
        loadRegistrosDia();
        
        // Adicionar animação visual
        const btn = document.getElementById(TIPOS_INFO[tipo].botao);
        
        btn.style.transform = 'scale(0.95)';
        setTimeout(() => btn.style.transform = 'scale(1)', 100);

    } catch (err) {
        console.error(err);
        showToast('Erro ao registrar ponto', 'error');
    }
}

async function loadRegistrosDia() {
    if (!appState.usuario) return;

    try {
        const res = await fetch(
            `${API_BASE}/registros/dia?usuario_id=${appState.usuario.id}`
        );

        const data = await res.json();
        appState.registrosDia = data.registros || [];

        renderRegistrosDia();
        atualizarBotoes();
        calcularResumo();

    } catch (err) {
        console.error(err);
    }
}

// Desabilita batidas já feitas e destaca a próxima
function atualizarBotoes() {
    const feitos = appState.registrosDia.map(r => TIPOS.indexOf(r.tipo));
    const ultimo = feitos.length ? Math.max(...feitos) : -1;

    TIPOS.forEach((tipo, i) => {
        const btn = document.getElementById(TIPOS_INFO[tipo].botao);
        btn.disabled = i <= ultimo;
        btn.classList.toggle('proximo', i === ultimo + 1);
    });
}

function renderRegistrosDia() {
    const container = document.getElementById('lista-registros-dia');

    if (appState.registrosDia.length === 0) {
        container.innerHTML = '<p class="empty-state">Nenhum registro ainda</p>';
        return;
    }

    container.innerHTML = appState.registrosDia.map(reg => {
        const hora = parseDataHora(reg.data_hora).toLocaleTimeString('pt-BR');
        const tipo = TIPOS_INFO[reg.tipo].rotulo;
        const classe = reg.tipo;

        return `
            <div class="registro-item">
                <div class="registro-tipo ${classe}">${tipo}</div>
                <div class="registro-hora">${hora}</div>
            </div>
        `;
    }).join('');
}

function calcularResumo() {
    if (appState.registrosDia.length === 0) {
        document.getElementById('primeira-entrada').textContent = '--:--';
        document.getElementById('ultima-saida').textContent = '--:--';
        document.getElementById('horas-trabalhadas').textContent = '0h';
        return;
    }

    const formatar = r => parseDataHora(r.data_hora)
        .toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

    const entrada = appState.registrosDia.find(r => r.tipo === 'entrada');
    const saida = appState.registrosDia.find(r => r.tipo === 'saida');

    document.getElementById('primeira-entrada').textContent = entrada ? formatar(entrada) : '--:--';
    document.getElementById('ultima-saida').textContent = saida ? formatar(saida) : '--:--';

    // Tempo trabalhado: entrada → saída (ou agora), menos o almoço fixo que cair no intervalo
    let totalMs = 0;

    if (entrada) {
        const ini = parseDataHora(entrada.data_hora);
        const fim = saida ? parseDataHora(saida.data_hora) : new Date();
        const marca = hms => new Date(ini.getFullYear(), ini.getMonth(), ini.getDate(), ...hms);
        const almocoMs = Math.max(0, Math.min(fim, marca(ALMOCO_FIM)) - Math.max(ini, marca(ALMOCO_INICIO)));

        totalMs = Math.max(0, fim - ini - almocoMs);
    }
    const totalMinutos = Math.max(0, totalMs / 60000);
    const horas = Math.floor(totalMinutos / 60);
    const minutos = Math.floor(totalMinutos % 60);

    document.getElementById('horas-trabalhadas').textContent = `${horas}h ${minutos}m`;
}

// ============================================
// HISTÓRICO
// ============================================

async function loadHistorico() {
    if (!appState.usuario) return;

    const dias = document.getElementById('filter-dias').value || 30;

    try {
        const res = await fetch(
            `${API_BASE}/registros/historico?usuario_id=${appState.usuario.id}&dias=${dias}`
        );

        const data = await res.json();
        appState.historico = data.registros || [];

        renderHistorico();

    } catch (err) {
        console.error(err);
    }
}

function renderHistorico() {
    const container = document.getElementById('lista-historico');

    if (appState.historico.length === 0) {
        container.innerHTML = '<p class="empty-state">Nenhum registro encontrado</p>';
        return;
    }

    // Agrupar por data
    const porData = {};

    appState.historico.forEach(reg => {
        const data = parseDataHora(reg.data_hora).toLocaleDateString('pt-BR');
        if (!porData[data]) porData[data] = [];
        porData[data].push(reg);
    });

    let html = '';

    Object.entries(porData).forEach(([data, registros]) => {
        html += `<div style="margin-bottom: 25px;">`;
        html += `<h3 style="font-size: 1.1rem; margin-bottom: 10px; color: var(--primary-color);">${data}</h3>`;

        registros.forEach(reg => {
            const hora = parseDataHora(reg.data_hora).toLocaleTimeString('pt-BR');
            const tipo = TIPOS_INFO[reg.tipo].rotulo;
            const classe = reg.tipo;

            html += `
                <div class="registro-item">
                    <div class="registro-tipo ${classe}">${tipo}</div>
                    <div class="registro-hora">${hora}</div>
                </div>
            `;
        });

        html += `</div>`;
    });

    container.innerHTML = html;
}

document.getElementById('filter-dias').addEventListener('change', loadHistorico);

// ============================================
// GERENCIAR USUÁRIOS
// ============================================

async function loadUsuarios() {
    try {
        const res = await fetch(`${API_BASE}/usuarios/`);
        const data = await res.json();
        appState.usuarios = data.usuarios || [];

        renderUsuarios();

    } catch (err) {
        console.error(err);
    }
}

function renderUsuarios() {
    const container = document.getElementById('lista-usuarios');

    if (appState.usuarios.length === 0) {
        container.innerHTML = '<p class="empty-state">Nenhum usuário encontrado</p>';
        return;
    }

    container.innerHTML = appState.usuarios.map(user => `
        <div class="usuario-card">
            <div class="usuario-header">
                <div class="usuario-nome">${escapeHtml(user.nome)}</div>
                <div class="usuario-status ${user.ativo ? 'ativo' : 'inativo'}">
                    ${user.ativo ? 'Ativo' : 'Inativo'}
                </div>
            </div>
            <div class="usuario-info">
                <div>📧 ${escapeHtml(user.email)}</div>
                ${user.cpf ? `<div>🪪 ${escapeHtml(user.cpf)}</div>` : ''}
                ${user.matricula ? `<div>🆔 ${escapeHtml(user.matricula)}</div>` : ''}
                ${user.departamento ? `<div>🏢 ${escapeHtml(user.departamento)}</div>` : ''}
                ${user.admin ? `<div>🔑 Administrador</div>` : ''}
            </div>
        </div>
    `).join('');
}

function escapeHtml(texto) {
    const div = document.createElement('div');
    div.textContent = texto ?? '';
    return div.innerHTML;
}

document.getElementById('btn-novo-usuario').addEventListener('click', () => {
    document.getElementById('modal-usuario').classList.add('active');
    document.getElementById('form-usuario').reset();
});

document.querySelector('.btn-close').addEventListener('click', () => {
    document.getElementById('modal-usuario').classList.remove('active');
});

document.getElementById('form-usuario').addEventListener('submit', async (e) => {
    e.preventDefault();

    const novoUsuario = {
        nome: document.getElementById('user-nome').value,
        email: document.getElementById('user-email').value,
        senha: document.getElementById('user-senha').value,
        cpf: document.getElementById('user-cpf').value,
        matricula: document.getElementById('user-matricula').value,
        departamento: document.getElementById('user-departamento').value,
        admin: document.getElementById('user-admin').checked
    };

    try {
        const res = await fetch(`${API_BASE}/usuarios/criar`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(novoUsuario)
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.erro, 'error');
            return;
        }

        showToast(data.mensagem, 'success');
        document.getElementById('modal-usuario').classList.remove('active');
        document.getElementById('form-usuario').reset();
        loadUsuarios();

    } catch (err) {
        console.error(err);
        showToast('Erro ao criar usuário', 'error');
    }
});

// ============================================
// RELATÓRIO, AJUSTES E CONFIGURAÇÃO
// ============================================

function mesAtual() {
    const hoje = new Date();
    return `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, '0')}`;
}

function dataHoje() {
    return `${mesAtual()}-${String(new Date().getDate()).padStart(2, '0')}`;
}

async function loadRelatorioForm() {
    await loadUsuarios();

    const opcoes = appState.usuarios
        .filter(u => u.ativo)
        .map(u => `<option value="${u.id}">${escapeHtml(u.nome)}</option>`)
        .join('');

    ['rel-usuario', 'adj-usuario'].forEach(id => {
        const select = document.getElementById(id);
        const atual = select.value;
        select.innerHTML = opcoes;
        if (atual) select.value = atual;
    });

    if (!document.getElementById('rel-mes').value) escreverMes(document.getElementById('rel-mes'), mesAtual());
    if (!document.getElementById('adj-data').value) escreverData(document.getElementById('adj-data'), dataHoje());
}

document.getElementById('btn-gerar-relatorio').addEventListener('click', () => {
    const usuarioId = document.getElementById('rel-usuario').value;
    const mes = lerMes(document.getElementById('rel-mes'));

    if (!usuarioId || !mes) {
        showToast('Selecione o funcionário e informe o mês (mm/aaaa)', 'error');
        return;
    }

    window.open(`relatorio.html?usuario_id=${usuarioId}&mes=${mes}`, '_blank');
});

document.getElementById('btn-ajustar').addEventListener('click', async () => {
    const campoHora = document.getElementById('adj-hora');
    const hora = lerHora(campoHora);
    const corpo = {
        usuario_id: document.getElementById('adj-usuario').value,
        data: lerData(document.getElementById('adj-data')),
        tipo: document.getElementById('adj-tipo').value,
        hora
    };

    if (!corpo.usuario_id || !corpo.data) {
        showToast('Selecione o funcionário e informe a data (dd/mm/aaaa)', 'error');
        return;
    }

    if (campoHora.value && !hora) {
        showToast('Hora inválida. Use hh:mm ou hh:mm:ss (24h)', 'error');
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/registros/manual`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(corpo)
        });
        const data = await res.json();

        showToast(data.mensagem || data.erro, res.ok ? 'success' : 'error');
        if (res.ok) loadRegistrosDia();
    } catch (err) {
        console.error(err);
        showToast('Erro ao salvar ajuste', 'error');
    }
});

let configState = { empregador: '', endereco: '', jornada: [] };

async function loadConfig() {
    try {
        const res = await fetch(`${API_BASE}/config`);
        configState = await res.json();

        document.getElementById('cfg-empregador').value = configState.empregador;
        document.getElementById('cfg-endereco').value = configState.endereco;
        document.querySelectorAll('#cfg-jornada input').forEach((input, i) => {
            input.value = configState.jornada[i];
        });
    } catch (err) {
        console.error(err);
    }
}

document.getElementById('btn-salvar-config').addEventListener('click', async () => {
    const corpo = {
        empregador: document.getElementById('cfg-empregador').value,
        endereco: document.getElementById('cfg-endereco').value,
        jornada: [...document.querySelectorAll('#cfg-jornada input')].map(i => Number(i.value || 0))
    };

    const { ok, data } = await postJson('/config', corpo);
    showToast(data.mensagem || data.erro, ok ? 'success' : 'error');
});

// ============================================
// LANÇAMENTOS: ATESTADOS E FERIADOS
// ============================================

async function postJson(caminho, corpo) {
    try {
        const res = await fetch(`${API_BASE}${caminho}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(corpo)
        });
        return { ok: res.ok, data: await res.json() };
    } catch (err) {
        console.error(err);
        return { ok: false, data: { erro: 'Erro de comunicação com o servidor' } };
    }
}

function fmtData(iso) {
    return iso.split('-').reverse().join('/');
}

document.querySelectorAll('.segmento').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.segmento').forEach(b => b.classList.toggle('active', b === btn));
        document.getElementById('seg-atestados').style.display = btn.dataset.seg === 'atestados' ? '' : 'none';
        document.getElementById('seg-feriados').style.display = btn.dataset.seg === 'feriados' ? '' : 'none';
    });
});

async function loadLancamentos() {
    await loadUsuarios();

    const opcoes = appState.usuarios
        .filter(u => u.ativo)
        .map(u => `<option value="${u.id}">${escapeHtml(u.nome)}</option>`)
        .join('');

    const atUsuario = document.getElementById('at-usuario');
    const atFiltro = document.getElementById('at-filtro-usuario');
    const usuarioAtual = atUsuario.value;
    const filtroAtual = atFiltro.value;
    atUsuario.innerHTML = opcoes;
    atFiltro.innerHTML = `<option value="">Todos os funcionários</option>${opcoes}`;
    if (usuarioAtual) atUsuario.value = usuarioAtual;
    atFiltro.value = filtroAtual;

    if (!document.getElementById('at-inicio').value) {
        escreverData(document.getElementById('at-inicio'), dataHoje());
        escreverData(document.getElementById('at-fim'), dataHoje());
    }

    const selAno = document.getElementById('fer-ano');
    if (!selAno.options.length) {
        const anoAtual = new Date().getFullYear();
        for (let a = anoAtual - 1; a <= anoAtual + 2; a++) {
            selAno.add(new Option(a, a, a === anoAtual, a === anoAtual));
        }
    }

    loadAtestados();
    loadFeriados();
}

// ---------- Atestados ----------

async function loadAtestados() {
    const usuarioId = document.getElementById('at-filtro-usuario').value;
    const container = document.getElementById('lista-atestados');

    try {
        const res = await fetch(`${API_BASE}/atestados${usuarioId ? `?usuario_id=${usuarioId}` : ''}`);
        const { atestados = [] } = await res.json();

        container.innerHTML = atestados.map(a => {
            const dias = Math.round((new Date(a.data_fim) - new Date(a.data_inicio)) / 86400000) + 1;
            const periodo = a.data_inicio === a.data_fim
                ? fmtData(a.data_inicio)
                : `${fmtData(a.data_inicio)} a ${fmtData(a.data_fim)} (${dias} dias)`;
            const abono = a.horas_abonadas ? ` · ${a.horas_abonadas}h abonadas` : '';

            return `
                <div class="item-lancamento">
                    <div>
                        <strong>${escapeHtml(a.nome)}</strong>
                        <div>${periodo}${abono}</div>
                        ${a.descricao ? `<small>${escapeHtml(a.descricao)}</small>` : ''}
                    </div>
                    <button type="button" class="btn-remover" data-id="${a.id}" aria-label="Remover">✕</button>
                </div>`;
        }).join('') || '<p class="empty-state">Nenhum atestado lançado</p>';

        container.querySelectorAll('.btn-remover').forEach(btn => {
            btn.addEventListener('click', async () => {
                if (!confirm('Remover este atestado?')) return;
                const { ok, data } = await postJson('/atestados/remover', { id: Number(btn.dataset.id) });
                showToast(data.mensagem || data.erro, ok ? 'success' : 'error');
                loadAtestados();
            });
        });
    } catch (err) {
        console.error(err);
    }
}

document.getElementById('at-filtro-usuario').addEventListener('change', loadAtestados);

document.getElementById('btn-add-atestado').addEventListener('click', async () => {
    const inicio = lerData(document.getElementById('at-inicio'));
    const fim = lerData(document.getElementById('at-fim')) || inicio;
    const corpo = {
        usuario_id: document.getElementById('at-usuario').value,
        data_inicio: inicio,
        data_fim: fim,
        horas_abonadas: document.getElementById('at-horas').value,
        descricao: document.getElementById('at-desc').value
    };

    if (!corpo.usuario_id || !corpo.data_inicio) {
        showToast('Informe o funcionário e a data inicial (dd/mm/aaaa)', 'error');
        return;
    }

    const { ok, data } = await postJson('/atestados', corpo);
    showToast(data.mensagem || data.erro, ok ? 'success' : 'error');

    if (ok) {
        document.getElementById('at-horas').value = '';
        document.getElementById('at-desc').value = '';
        loadAtestados();
    }
});

// ---------- Feriados ----------

async function loadFeriados() {
    const ano = document.getElementById('fer-ano').value;
    const container = document.getElementById('lista-feriados');

    try {
        const res = await fetch(`${API_BASE}/feriados?ano=${ano}`);
        const { feriados = [] } = await res.json();

        container.innerHTML = feriados.map(f => `
            <div class="item-lancamento">
                <div>
                    <strong>${fmtData(f.data)}</strong>
                    <span class="dia-semana">${f.dia_semana.toLowerCase().replace('terca', 'terça').replace('sabado', 'sábado')}</span>
                    <div>${escapeHtml(f.descricao)}${f.anual ? ' <span class="selo">todo ano</span>' : ''}</div>
                </div>
                <button type="button" class="btn-remover" data-chave="${f.chave}" data-anual="${f.anual}" aria-label="Remover">✕</button>
            </div>`).join('') || '<p class="empty-state">Nenhum feriado neste ano</p>';

        container.querySelectorAll('.btn-remover').forEach(btn => {
            btn.addEventListener('click', async () => {
                const aviso = btn.dataset.anual === 'true'
                    ? 'Este feriado se repete todo ano. Remover de todos os anos?'
                    : 'Remover este feriado?';
                if (!confirm(aviso)) return;
                const { ok, data } = await postJson('/feriados/remover', { chave: btn.dataset.chave });
                showToast(data.mensagem || data.erro, ok ? 'success' : 'error');
                loadFeriados();
            });
        });
    } catch (err) {
        console.error(err);
    }
}

document.getElementById('fer-ano').addEventListener('change', loadFeriados);

async function lancarFeriado(data, descricao, anual) {
    const { ok, data: resp } = await postJson('/feriados', { data, descricao, anual });
    showToast(resp.mensagem || resp.erro, ok ? 'success' : 'error');
    if (ok) {
        // Mostra o ano do feriado lançado
        const ano = data.slice(0, 4);
        const selAno = document.getElementById('fer-ano');
        if ([...selAno.options].some(o => o.value === ano)) selAno.value = ano;
        loadFeriados();
    }
    return ok;
}

document.getElementById('btn-add-feriado').addEventListener('click', async () => {
    const data = lerData(document.getElementById('fer-data'));

    if (!data) {
        showToast('Informe a data do feriado (dd/mm/aaaa)', 'error');
        return;
    }

    const ok = await lancarFeriado(
        data,
        document.getElementById('fer-desc').value,
        document.getElementById('fer-anual').checked
    );

    if (ok) {
        document.getElementById('fer-data').value = '';
        document.getElementById('fer-desc').value = '';
        document.getElementById('fer-anual').checked = false;
    }
});

// Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher)
function pascoa(ano) {
    const a = ano % 19, b = Math.floor(ano / 100), c = ano % 100;
    const d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25);
    const g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30;
    const i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7;
    const m = Math.floor((a + 11 * h + 22 * l) / 451);
    const mes = Math.floor((h + l - 7 * m + 114) / 31);
    const dia = ((h + l - 7 * m + 114) % 31) + 1;
    return new Date(ano, mes - 1, dia);
}

document.getElementById('btn-add-movel').addEventListener('click', () => {
    const ano = Number(document.getElementById('fer-ano').value);
    const base = pascoa(ano);
    const moveis = {
        carnaval: [-47, 'CARNAVAL'],
        sexta: [-2, 'SEXTA-FEIRA SANTA'],
        corpus: [60, 'CORPUS CHRISTI']
    };
    const [dias, descricao] = moveis[document.getElementById('fer-movel').value];
    const d = new Date(base.getFullYear(), base.getMonth(), base.getDate() + dias);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

    lancarFeriado(iso, descricao, false);
});

// ============================================
// INTERFACE
// ============================================

function updateUserInfo() {
    if (!appState.usuario) return;

    document.querySelector('.nome-usuario').textContent = appState.usuario.nome;

    // Relatórios e ajustes só aparecem para administradores
    document.querySelectorAll('.admin-only').forEach(el => {
        el.style.display = appState.usuario.admin ? '' : 'none';
    });
}

function updateHora() {
    const agora = new Date();
    const hora = agora.toLocaleTimeString('pt-BR');
    document.getElementById('hora-atual').textContent = hora;
}

function showToast(mensagem, tipo = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = mensagem;
    toast.className = `toast show ${tipo}`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function setupEventListeners() {
    // Event listeners adicionais aqui
}

// Autorefresh dos dados a cada 30 segundos
setInterval(() => {
    if (document.getElementById('main-screen').classList.contains('active')) {
        loadRegistrosDia();
    }
}, 30000);

// Prevenir que a página saia sem salvar (opcional)
window.addEventListener('beforeunload', (e) => {
    // Pode adicionar lógica adicional aqui
});
