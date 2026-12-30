// Campos de data/hora no padrão brasileiro (independem do idioma do navegador)

const MASCARAS = {
    data: { digitos: 8, cortes: [2, 4], sep: '/' },
    mes: { digitos: 6, cortes: [2], sep: '/' },
    hora: { digitos: 6, cortes: [2, 4], sep: ':' }
};

function aplicarMascara(input) {
    const { digitos, cortes, sep } = MASCARAS[input.dataset.mask];
    const nums = input.value.replace(/\D/g, '').slice(0, digitos);
    let saida = '';

    for (let i = 0; i < nums.length; i++) {
        if (cortes.includes(i)) saida += sep;
        saida += nums[i];
    }
    input.value = saida;
}

document.querySelectorAll('[data-mask]').forEach(input => {
    input.setAttribute('inputmode', 'numeric');
    input.setAttribute('autocomplete', 'off');
    input.addEventListener('input', () => aplicarMascara(input));
});

function diaValido(ano, mes, dia) {
    const d = new Date(ano, mes - 1, dia);
    return d.getFullYear() === ano && d.getMonth() === mes - 1 && d.getDate() === dia;
}

// "dd/mm/aaaa" -> "AAAA-MM-DD" ('' se vazio ou inválido)
function lerData(input) {
    const m = input.value.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
    if (!m || !diaValido(+m[3], +m[2], +m[1])) return '';
    return `${m[3]}-${m[2]}-${m[1]}`;
}

// "mm/aaaa" -> "AAAA-MM"
function lerMes(input) {
    const m = input.value.match(/^(\d{2})\/(\d{4})$/);
    if (!m || +m[1] < 1 || +m[1] > 12 || +m[2] < 2000) return '';
    return `${m[2]}-${m[1]}`;
}

// "hh:mm[:ss]" -> "HH:MM:SS"
function lerHora(input) {
    const m = input.value.match(/^(\d{2}):(\d{2})(?::(\d{2}))?$/);
    if (!m || +m[1] > 23 || +m[2] > 59 || +(m[3] || 0) > 59) return '';
    return `${m[1]}:${m[2]}:${m[3] || '00'}`;
}

// "AAAA-MM-DD" -> "dd/mm/aaaa"
function escreverData(input, iso) {
    input.value = iso ? iso.split('-').reverse().join('/') : '';
}

// "AAAA-MM" -> "mm/aaaa"
function escreverMes(input, iso) {
    input.value = iso ? iso.split('-').reverse().join('/') : '';
}
