const historyNode = document.querySelector('#history');
let historySteps = [];
try {
    historySteps = JSON.parse(historyNode?.textContent || '[]');
    if (!Array.isArray(historySteps)) historySteps = [];
} catch (_error) {
    historySteps = [];
}

const previous = document.querySelector('#previous');
const next = document.querySelector('#next');
const position = document.querySelector('#position');
const change = document.querySelector('#change-type');
const beforeCode = document.querySelector('#before-code');
const currentCode = document.querySelector('#current-code');
const csrf = document.querySelector('meta[name=csrf-token]')?.content;
let index = Math.max(0, historySteps.length - 1);

function changedRange(before, after) {
    let start = 0;
    let suffix = 0;
    const limit = Math.min(before.length, after.length);
    while (start < limit && before[start] === after[start]) start += 1;
    while (suffix < limit - start && before.at(-1 - suffix) === after.at(-1 - suffix)) suffix += 1;
    return { start, suffix };
}

function showCode(target, code, { start, suffix }) {
    if (!target) return;
    const end = code.length - suffix;
    const highlight = document.createElement('mark');
    highlight.textContent = code.slice(start, end);
    target.replaceChildren(code.slice(0, start), highlight, code.slice(end));
}

function render() {
    if (!historySteps.length) {
        if (position) position.textContent = 'Sin historial de edición';
        if (change) change.textContent = 'Solo está el código final entregado.';
        if (previous) previous.disabled = true;
        if (next) next.disabled = true;
        showCode(beforeCode, '', { start: 0, suffix: 0 });
        showCode(currentCode, '', { start: 0, suffix: 0 });
        return;
    }
    const step = historySteps[index] ?? { kind: 'typing', code: '', pasted_chars: 0 };
    const before = historySteps[index - 1]?.code ?? '';
    const code = typeof step.code === 'string' ? step.code : '';
    const range = changedRange(before, code);
    showCode(beforeCode, before, range);
    showCode(currentCode, code, range);
    if (position) position.textContent = `Paso ${index + 1} de ${historySteps.length}`;
    if (change) {
        change.textContent = step.kind === 'paste'
            ? `Pegado de ${step.pasted_chars ?? 0} caracteres`
            : 'Edición en el editor';
    }
    if (previous) previous.disabled = index === 0;
    if (next) next.disabled = index >= historySteps.length - 1;
}

async function postJson(form, extra = {}) {
    const action = form.getAttribute('action');
    const token = form.querySelector('input[name=_token]')?.value || csrf;
    const response = await fetch(action, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            'X-CSRF-TOKEN': token,
            'X-Requested-With': 'XMLHttpRequest',
        },
        body: JSON.stringify(extra),
        credentials: 'same-origin',
    });
    return { response, json: await response.json().catch(() => ({})) };
}

document.querySelectorAll('form[data-label] button[name=agrees]').forEach((button) => {
    button.addEventListener('click', async (event) => {
        event.preventDefault();
        const form = button.closest('form');
        const agrees = button.value === '1';
        const { response, json } = await postJson(form, { agrees, note: agrees ? 'Coincide' : 'No coincide' });
        alert(response.ok ? 'Etiqueta guardada.' : (json.message || 'No se pudo guardar la etiqueta.'));
    });
});

document.querySelector('form[data-assist]')?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const out = form.querySelector('[data-assist-out]');
    if (out) out.textContent = 'Generando…';
    const { response, json } = await postJson(form, {});
    if (!response.ok) {
        if (out) out.textContent = json.message || 'No se pudo pedir el asistente.';
        return;
    }
    const data = json.data ?? json;
    const questions = (data.suggested_questions || []).map((q) => `• ${q}`).join('\n');
    if (out) out.textContent = `${data.summary || ''}\n${questions}`.trim();
});

const gradeForm = document.querySelector('form[data-grade]');
gradeForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    event.stopPropagation();
    const form = event.currentTarget;
    const status = form.querySelector('[data-grade-status]');
    const submitBtn = form.querySelector('[data-grade-submit]') || form.querySelector('button[type=submit]');
    const score = Number(form.querySelector('input[name=score]:checked')?.value || 0);
    const decision = form.querySelector('input[name=decision]:checked')?.value;
    const note = form.querySelector('textarea[name=note]')?.value?.trim() || '';
    status?.classList.remove('is-error');
    if (![2, 3, 4, 5].includes(score) || !decision) {
        if (status) {
            status.classList.add('is-error');
            status.textContent = 'Elige una nota de 2 a 5 y si apruebas o pides corrección.';
        }
        return;
    }
    if (submitBtn) submitBtn.disabled = true;
    if (status) status.textContent = 'Guardando nota…';
    try {
        const { response, json } = await postJson(form, { score, decision, note: note || null });
        if (!response.ok) {
            const first = Object.values(json.errors || {})[0];
            throw new Error(
                (Array.isArray(first) ? first[0] : null)
                || json.message
                || 'No se pudo guardar la nota.',
            );
        }
        const data = json.data || {};
        const left = data.attempts_left;
        const msg = data.decision === 'approved'
            ? `Nota guardada: ${data.score}/5 · aprobada. Avisamos al estudiante.`
            : (typeof left === 'number'
                ? `Nota guardada: ${data.score}/5 · pediste corrección. Avisamos al estudiante (le quedan ${left} intento${left === 1 ? '' : 's'}).`
                : `Nota guardada: ${data.score}/5 · pediste corrección. Avisamos al estudiante.`);
        if (status) status.textContent = msg;
        let banner = document.querySelector('[data-grade-banner]');
        if (!banner) {
            banner = document.createElement('p');
            banner.className = 'grade-saved-banner';
            banner.setAttribute('data-grade-banner', '1');
            banner.setAttribute('role', 'status');
            form.appendChild(banner);
        }
        banner.textContent = msg;
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Nota guardada';
        }
    } catch (error) {
        if (submitBtn) submitBtn.disabled = false;
        if (status) {
            status.classList.add('is-error');
            status.textContent = error.message || 'No se pudo guardar la nota.';
        }
    }
});

previous?.addEventListener('click', () => {
    index -= 1;
    render();
});
next?.addEventListener('click', () => {
    index += 1;
    render();
});
render();
