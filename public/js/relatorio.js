const params = new URLSearchParams(window.location.search);
const usuarioId = params.get('usuario_id');
const mesInput = document.getElementById('mes');

escreverMes(mesInput, params.get('mes') || '');

function esc(texto) {
    const div = document.createElement('div');
    div.textContent = texto ?? '';
    return div.innerHTML;
}

async function carregar() {
    const folha = document.getElementById('folha');

    try {
        const res = await fetch(
            `${window.location.origin}/api/relatorio?usuario_id=${encodeURIComponent(usuarioId)}&mes=${encodeURIComponent(params.get('mes') || '')}`
        );
        const r = await res.json();

        if (!res.ok) {
            folha.innerHTML = `<p class="carregando">${esc(r.erro)}</p>`;
            return;
        }

        folha.innerHTML = montar(r);
        document.title = `Relatório de Ponto - ${r.funcionario.nome} - ${r.mes_referencia}`;
    } catch (err) {
        console.error(err);
        folha.innerHTML = '<p class="carregando">Erro ao carregar o relatório</p>';
    }
}

function montar(r) {
    const f = r.funcionario;
    const t = r.totais;

    const linhas = r.linhas.map(l => `
        <tr class="${['FERIADO', 'ATESTADO'].includes(l.entrada) ? 'feriado' : ''}">
            <td>${l.data}</td>
            <td class="esq">${l.dia_semana}</td>
            <td>${l.entrada}</td>
            <td>${l.inicio_almoco}</td>
            <td>${l.fim_almoco}</td>
            <td>${l.saida}</td>
            <td>${l.a_trabalhar}</td>
            <td>${l.trabalhadas}</td>
            <td>${l.extras}</td>
            <td>${l.nao_trab}</td>
            <td class="obs">${esc(l.obs)}</td>
        </tr>`).join('');

    return `
        <header class="cabecalho">
            <div class="cab-esq">
                <strong>${esc(r.empregador)}</strong>
                <strong>${esc(r.endereco)}</strong>
                <strong>Relatório de Ponto do Funcionário</strong>
            </div>
            <div class="cab-dir">
                <span>Página......: 1</span>
                <span>Data.........: ${r.data_emissao}</span>
            </div>
        </header>

        <div class="mes-ref">MÊS DE REFERÊNCIA: ${esc(r.mes_referencia)}</div>

        <table>
            <thead>
                <tr>
                    <th>DATA</th>
                    <th class="esq">DIA DA SEMANA</th>
                    <th>ENTRADA</th>
                    <th>INÍCIO<br>ALMOÇO</th>
                    <th>TÉRMINO<br>ALMOÇO</th>
                    <th>SAÍDA</th>
                    <th>HORAS A<br>TRABALHAR</th>
                    <th>HORAS<br>TRABALHADAS</th>
                    <th>HORAS<br>EXTRAS</th>
                    <th>HORAS<br>NÃO TRAB.</th>
                    <th class="obs">OBSERVAÇÕES</th>
                </tr>
            </thead>
            <tbody>
                <tr class="funcionario">
                    <td colspan="11">FUNCIONÁRIO: ${esc(f.codigo)} - ${esc(f.nome)}</td>
                </tr>
                ${linhas}
            </tbody>
            <tfoot>
                <tr>
                    <td colspan="6" class="totais-rotulo">T O T A I S :</td>
                    <td>${t.a_trabalhar}</td>
                    <td>${t.trabalhadas}</td>
                    <td>${t.extras}</td>
                    <td>${t.nao_trab}</td>
                    <td class="obs">${t.saldo} ( ${t.saldo_sinal} )</td>
                </tr>
            </tfoot>
        </table>

        <footer class="assinatura">
            <div class="linha"></div>
            <strong>${esc(f.nome)}</strong>
            <strong>${esc(f.cpf)}</strong>
        </footer>`;
}

mesInput.addEventListener('input', () => {
    const mes = lerMes(mesInput);
    if (!mes || mes === params.get('mes')) return;
    params.set('mes', mes);
    history.replaceState(null, '', `?${params}`);
    carregar();
});

document.getElementById('btn-imprimir').addEventListener('click', () => window.print());

carregar();
