for (const form of document.querySelectorAll('.editor')) {
    const input = form.elements.code;
    const steps = form.querySelector('[data-steps]');
    const result = form.querySelector('[data-result]');
    const submit = form.querySelector('button[type=submit]');
    const history = [];
    let timer;
    let paste;
    let enunciadoCopied = false;
    let enunciadoCoverage = 0;

    const brief = document.getElementById('exercise-brief');
    const enunciadoNode = brief?.querySelector('[data-enunciado-text]');
    const enunciadoFull = (enunciadoNode?.textContent ?? '').replace(/\s+/g, ' ').trim();
    const coverageNeeded = 0.7;

    function normalize(text) {
        return (text ?? '').replace(/\s+/g, ' ').trim();
    }

    function markEnunciadoCopy(selectedText) {
        if (!enunciadoFull) return;
        const selected = normalize(selectedText);
        if (!selected) return;
        const coverage = Math.min(1, selected.length / enunciadoFull.length);
        // Cubre casi todo el enunciado, o incluye la marca canaria tipica.
        const hitsCanary = /ILIA-CANARY-/i.test(selected);
        if (coverage >= coverageNeeded || (hitsCanary && coverage >= 0.4)) {
            enunciadoCopied = true;
            enunciadoCoverage = Math.max(enunciadoCoverage, coverage);
            steps.textContent = `${history.length} pasos · ${history.filter((step) => step.kind === 'paste').length} pegados · enunciado copiado`;
        }
    }

    brief?.addEventListener('copy', () => {
        markEnunciadoCopy(window.getSelection()?.toString() ?? '');
    });
    brief?.addEventListener('cut', () => {
        markEnunciadoCopy(window.getSelection()?.toString() ?? '');
    });

    function record(kind, chars = 0) {
        clearTimeout(timer);
        if (kind === 'typing' && input.value === (history.at(-1)?.code ?? '')) return;

        history.push({ kind, code: input.value, pasted_chars: chars });
        const pastes = history.filter((step) => step.kind === 'paste').length;
        const extra = enunciadoCopied ? ' · enunciado copiado' : '';
        steps.textContent = `${history.length} pasos · ${pastes} pegados${extra}`;

        if (history.length === 100) {
            input.readOnly = true;
            result.textContent = 'Se alcanzó el límite de 100 pasos. Puedes entregar el código actual.';
        }
    }

    input.addEventListener('paste', (event) => {
        if (input.readOnly) return;
        record('typing');
        if (input.readOnly) {
            event.preventDefault();
            return;
        }
        const clip = event.clipboardData?.getData('text') ?? '';
        if (clip) markEnunciadoCopy(clip);
        const start = input.selectionStart;
        const remaining = input.value.length - (input.selectionEnd - start);
        paste = { start, remaining };
        // Si el navegador no inserta el contenido, no queda un pegado pendiente.
        setTimeout(() => { paste = undefined; }, 0);
    });

    input.addEventListener('input', (event) => {
        clearTimeout(timer);
        if (event.inputType === 'insertFromPaste' && paste) {
            const insertedLength = input.value.length - paste.remaining;
            const chars = Array.from(input.value.slice(paste.start, paste.start + insertedLength)).length;
            if (chars > 0) {
                record('paste', chars);
                return;
            }
        }
        timer = setTimeout(() => record('typing'), 650);
    });

    const runOut = form.querySelector('[data-run-out]');
    const scanOut = form.querySelector('[data-scan-out]');
    const uploadInput = form.querySelector('[data-upload]');

    // Si hay código previo (corrección), arranca el historial desde ahí.
    if (input.value.trim() && form.dataset.canResubmit === '1') {
        history.push({ kind: 'typing', code: input.value, pasted_chars: 0 });
        steps.textContent = '1 pasos · 0 pegados · borrador previo';
    }

    function showScan(messages, clean) {
        if (!scanOut) return;
        scanOut.hidden = false;
        scanOut.classList.toggle('is-clean', Boolean(clean));
        scanOut.textContent = messages.join(' ');
    }

    uploadInput?.addEventListener('change', async () => {
        const file = uploadInput.files?.[0];
        uploadInput.value = '';
        if (!file) return;
        result.classList.remove('error', 'success');
        result.textContent = `Subiendo ${file.name}…`;
        if (scanOut) {
            scanOut.hidden = true;
            scanOut.textContent = '';
        }
        try {
            const body = new FormData();
            body.append('file', file);
            const response = await fetch(`/api/practica/tareas/${form.dataset.exercise}/archivo`, {
                method: 'POST',
                headers: {
                    Accept: 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name=csrf-token]').content,
                },
                body,
                credentials: 'same-origin',
            });
            const payload = await response.json().catch(() => ({}));
            if (!response.ok) {
                throw new Error(payload.message || 'No se pudo leer el archivo.');
            }
            const data = payload.data ?? {};
            const code = typeof data.code === 'string' ? data.code : '';
            if (!code.trim()) throw new Error('El archivo no trae código legible.');
            input.value = code.slice(0, 10000);
            input.readOnly = false;
            record('paste', Array.from(code).length);
            markEnunciadoCopy(code);
            const signals = Array.isArray(data.signals) ? data.signals : [];
            if (signals.length) {
                showScan([`Archivo «${data.filename || file.name}» cargado.`, ...signals], false);
                result.classList.add('error');
                result.textContent = 'Archivo cargado con señales. Revisa antes de entregar.';
            } else {
                showScan([`Archivo «${data.filename || file.name}» cargado. Sin marcas de agua evidentes en el escaneo previo.`], true);
                result.classList.add('success');
                result.textContent = 'Archivo cargado. Puedes ejecutar tests o entregar.';
            }
        } catch (error) {
            result.classList.add('error');
            result.textContent = error.message || 'No se pudo subir el archivo.';
        }
    });

    form.querySelector('[data-run]')?.addEventListener('click', async () => {
        record('typing');
        if (!input.value.trim()) {
            result.classList.add('error');
            result.textContent = 'Escribe código antes de ejecutar.';
            return;
        }
        result.classList.remove('error', 'success');
        result.textContent = 'Ejecutando casos públicos…';
        if (runOut) {
            runOut.hidden = true;
            runOut.textContent = '';
        }
        try {
            const response = await fetch(`/api/practica/tareas/${form.dataset.exercise}/ejecutar`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name=csrf-token]').content,
                },
                body: JSON.stringify({ code: input.value, language: form.dataset.language }),
            });
            const body = await response.json().catch(() => ({}));
            if (!response.ok) {
                throw new Error(body.message || (response.status === 503
                    ? 'El entorno de ejecución no está disponible.'
                    : 'No se pudo ejecutar.'));
            }
            const data = body.data ?? {};
            if (data.status === 'error' || data.error) {
                const detail = {
                    runtime_missing: 'Falta el intérprete (Python/Node) en el servidor.',
                    language_unsupported: 'Lenguaje no soportado.',
                }[data.error] || data.error || 'La ejecución falló.';
                throw new Error(detail);
            }
            if (data.status === 'pending_review') {
                result.textContent = 'Esta tarea se revisa manualmente por el instructor.';
                return;
            }
            const rows = data.public_results ?? [];
            const lines = rows.map((row) => `${row.passed ? '✓' : '✗'} ${row.name}${row.stdout ? ` → ${row.stdout}` : ''}`);
            const summary = rows.length
                ? `${data.passed ?? rows.filter((r) => r.passed).length} ok · ${data.failed ?? rows.filter((r) => !r.passed).length} falla`
                : (data.status || 'sin casos');
            const hidden = data.hidden_failed
                ? ` ${data.hidden_failed} casos ocultos se evalúan al entregar.`
                : '';
            result.classList.toggle('error', (data.failed ?? 0) > 0 || data.status === 'failed');
            result.classList.toggle('success', data.status === 'passed');
            result.textContent = summary + hidden;
            if (runOut && lines.length) {
                runOut.hidden = false;
                runOut.textContent = lines.join('\n');
            }
        } catch (error) {
            result.classList.add('error');
            result.textContent = error.message || 'No se pudo ejecutar.';
        }
    });

    const explainBox = form.querySelector('[data-explain]');
    const explainStatus = form.querySelector('[data-explain-status]');
    const saveExplain = form.querySelector('[data-save-explain]');

    function showExplainStatus(message, ok) {
        if (explainStatus) {
            explainStatus.hidden = false;
            explainStatus.textContent = message;
            explainStatus.classList.toggle('error', !ok);
            explainStatus.classList.toggle('success', ok);
        }
        result.classList.toggle('error', !ok);
        result.classList.toggle('success', ok);
        result.textContent = message;
    }

    saveExplain?.addEventListener('click', async () => {
        const submissionId = form.dataset.submission;
        const body = (form.querySelector('[name=explanation]')?.value ?? '').trim();
        if (!submissionId) {
            showExplainStatus('Primero entrega el código; luego guarda la explicación.', false);
            return;
        }
        if (body.length < 10) {
            showExplainStatus('Escribe al menos 10 caracteres explicando qué hace tu solución.', false);
            return;
        }
        saveExplain.disabled = true;
        showExplainStatus('Guardando explicación…', true);
        try {
            const response = await fetch(`/api/practica/entregas/${submissionId}/explicacion`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name=csrf-token]').content,
                },
                body: JSON.stringify({ body }),
            });
            const payload = await response.json().catch(() => ({}));
            if (!response.ok) {
                const first = Object.values(payload.errors ?? {})[0];
                throw new Error(
                    (Array.isArray(first) ? first[0] : null)
                    || payload.message
                    || 'No se pudo guardar la explicación.',
                );
            }
            showExplainStatus('Explicación guardada.', true);
            saveExplain.textContent = 'Guardada';
        } catch (error) {
            saveExplain.disabled = false;
            showExplainStatus(error.message || 'No se pudo guardar la explicación.', false);
        }
    });

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        record('typing');
        const payload = {
            exercise_id: Number(form.dataset.exercise),
            language: form.dataset.language,
            code: input.value,
            history,
            ai_usage: form.elements.ai_usage.value,
            enunciado_copied: enunciadoCopied,
        };

        if (!payload.code.trim()) {
            result.textContent = 'Escribe el código antes de entregar.';
            return;
        }

        submit.disabled = true;
        input.readOnly = true;
        form.elements.ai_usage.disabled = true;
        result.classList.remove('error');
        result.textContent = 'Enviando…';

        try {
            const response = await fetch(form.action, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name=csrf-token]').content,
                },
                body: JSON.stringify(payload),
            });
            const body = await response.json();
            if (!response.ok) {
                throw new Error(response.status === 419 || response.status === 401
                    ? 'La sesión venció. Copia tu código antes de volver a iniciar sesión.'
                    : Object.values(body.errors ?? {})[0]?.[0] ?? 'No se pudo guardar la entrega.');
            }
            const risk = body.data.ai_risk;
            const left = body.data.attempts_left;
            result.textContent = `Entrega #${body.data.submission_id} enviada a revisión.`;
            if (typeof left === 'number') {
                result.textContent += left > 0
                    ? ` Te quedan ${left} intento${left === 1 ? '' : 's'} si piden corrección.`
                    : ' Era tu último intento.';
            }
            if (risk?.reasons?.length) {
                result.textContent += ' ' + risk.reasons[0];
            }
            result.classList.add('success');
            form.dataset.submission = String(body.data.submission_id);
            form.dataset.canResubmit = '0';
            form.dataset.awaiting = '1';
            form.querySelector('[data-attempts-link]')?.removeAttribute('hidden');
            if (submit) {
                submit.disabled = true;
                submit.textContent = 'En revisión';
            }
            const upload = form.querySelector('[data-upload]');
            if (upload) upload.disabled = true;
            // Pedimos explicación siempre tras entregar; antes solo salía con riesgo medio/alto.
            explainBox?.removeAttribute('hidden');
            explainBox?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } catch (error) {
            submit.disabled = false;
            input.readOnly = history.length >= 100;
            form.elements.ai_usage.disabled = false;
            result.classList.add('error');
            const msg = bodyMessage(error);
            result.textContent = msg;
        }
    });
}

function bodyMessage(error) {
    if (error instanceof TypeError) return 'No se pudo conectar con el módulo.';
    return error.message || 'No se pudo guardar la entrega.';
}
