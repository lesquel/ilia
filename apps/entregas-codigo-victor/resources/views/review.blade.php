@extends('layout')
@section('title', 'Revisar entrega')
@section('content')
    <a class="back" href="{{ route('module.instructor.exercise', ['id'=>$submission->exercise_id,'student'=>$submission->student_id]) }}">← Volver a entregas</a>
    @php
        $band = $assessment->band ?? null;
        $bandLabel = ['low' => 'Bajo', 'medium' => 'Medio', 'high' => 'Alto'][$band] ?? 'Sin calcular';
        $correo = $submission->ilia_email ?: $submission->email;
    @endphp
    <h1>{{ $submission->title }}</h1>
    <p>
        <strong>{{ $submission->name }}</strong>
        · {{ $correo }}
        · Entrega #{{ $submission->id }}
    </p>

    <section class="card risk-card" aria-labelledby="semaforo-heading">
        <div class="risk-head">
            <div>
                <h2 id="semaforo-heading">Semáforo de riesgo</h2>
                <p class="hint">Señal automática por historial, pegados y marcas. Tú decides la nota.</p>
            </div>
            <div class="semaforo" data-band="{{ $band ?? 'none' }}" role="img" aria-label="Riesgo {{ $bandLabel }}">
                <span class="luz luz-high @if($band==='high') is-on @endif" title="Alto"></span>
                <span class="luz luz-medium @if($band==='medium') is-on @endif" title="Medio"></span>
                <span class="luz luz-low @if($band==='low') is-on @endif" title="Bajo"></span>
            </div>
        </div>
        <p class="risk-band risk-band-{{ $band ?? 'none' }}">
            Riesgo <strong>{{ $bandLabel }}</strong>
            @if($assessment) · puntuación {{ $assessment->score }}@endif
        </p>
        @if(!empty($signalLabels))
            <ul class="signals-human">
                @foreach($signalLabels as $label)
                    <li>{{ $label }}</li>
                @endforeach
            </ul>
        @endif
    </section>

    <dl class="metrics">
        <div><dt>Pasos registrados</dt><dd>{{ $summary['step_count'] }}</dd></div>
        <div><dt>Pegados observados</dt><dd>{{ $summary['paste_count'] }}</dd></div>
        <div><dt>Mayor pegado</dt><dd>{{ $summary['largest_paste_chars'] }} caracteres</dd></div>
        <div><dt>Uso de IA declarado</dt><dd>{{ ['none' => 'Ninguno', 'consultation' => 'Consulta', 'generation' => 'Generación de código'][$submission->ai_usage] ?? $submission->ai_usage }}</dd></div>
        @if($run)
        <div><dt>Tests al entregar</dt><dd>{{ $run->passed }} ok · {{ $run->failed }} falla</dd></div>
        @else
        <div><dt>Evaluación</dt><dd>Revisión manual del instructor</dd></div>
        @endif
        @if($grade)
        <div><dt>Tu nota</dt><dd>{{ $grade->score }} / 5 · {{ $grade->decision === 'approved' ? 'Aprobada' : 'A corregir' }}</dd></div>
        @endif
    </dl>

    <section class="card grade-card" aria-labelledby="grade-heading">
        <h2 id="grade-heading">Calificar entrega</h2>
        <p class="hint">Pon una nota de <strong>2 a 5</strong> y decide si la apruebas o pides corrección.</p>
        <form data-grade action="{{ url('/api/practica/entregas/'.$submission->id.'/nota') }}" method="POST">
            @csrf
            <div class="grade-scores" role="group" aria-label="Nota de 2 a 5">
                @foreach([2, 3, 4, 5] as $score)
                    <label class="grade-score">
                        <input type="radio" name="score" value="{{ $score }}" @checked((int)($grade->score ?? 0) === $score) required>
                        <span>{{ $score }}</span>
                    </label>
                @endforeach
            </div>
            <div class="grade-decision" role="group" aria-label="Decisión">
                <label><input type="radio" name="decision" value="approved" @checked(($grade->decision ?? 'approved') === 'approved') required> Aprobar</label>
                <label><input type="radio" name="decision" value="revise" @checked(($grade->decision ?? '') === 'revise')> Pedir corrección</label>
            </div>
            <label class="field">Comentario (opcional)
                <textarea name="note" maxlength="500" rows="3" placeholder="Qué estuvo bien o qué debe mejorar…">{{ $grade->note ?? '' }}</textarea>
            </label>
            <button type="submit" data-grade-submit>Guardar nota</button>
            <p role="status" aria-live="polite" data-grade-status></p>
        </form>
    </section>

    <section class="card">
        <h2>Código entregado</h2>
        <pre class="code-final" tabindex="0">{{ $submission->code }}</pre>
    </section>

    @if($assessment)
    <section class="card">
        <h2>Validar la señal</h2>
        <p class="hint">¿Coincide el semáforo con lo que ves en el código y el historial?</p>
        <form data-label action="{{ url('/api/practica/entregas/'.$submission->id.'/etiqueta') }}" method="POST">
            @csrf
            <button type="submit" name="agrees" value="1">Coincide</button>
            <button type="submit" name="agrees" value="0">No coincide</button>
        </form>
        <form data-assist action="{{ url('/api/practica/entregas/'.$submission->id.'/asistente') }}" method="POST">
            @csrf
            <button type="submit">Preguntas de la rúbrica</button>
            <pre data-assist-out></pre>
        </form>
    </section>
    @endif
    @if($explanation)
    <section class="card">
        <h2>Explicación del estudiante</h2>
        <p class="preserve">{{ $explanation }}</p>
    </section>
    @endif
    @if($publicTests->isNotEmpty())
    <section class="card">
        <h2>Casos públicos de la tarea</h2>
        <ul>
            @foreach($publicTests as $test)
                <li><strong>{{ $test->name }}</strong>: <code>{{ $test->stdin }}</code> → <code>{{ $test->expected_stdout }}</code></li>
            @endforeach
        </ul>
    </section>
    @endif
    <section class="card">
        <div class="row">
            <h2>Historial de edición</h2>
            <div class="row controls">
                <button type="button" class="secondary" id="previous">← Anterior</button>
                <span id="position" aria-live="polite"></span>
                <button type="button" class="secondary" id="next">Siguiente →</button>
            </div>
        </div>
        <p id="change-type"></p>
        <div class="compare">
            <div><h3>Versión anterior</h3><pre id="before-code" tabindex="0"></pre></div>
            <div><h3>Versión de este paso</h3><pre id="current-code" tabindex="0"></pre></div>
        </div>
        <p class="hint">El historial registra cambios reportados por el editor. Los pegados pueden provenir de diferentes fuentes.</p>
    </section>
    <script id="history" type="application/json">{!! json_encode($history, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_THROW_ON_ERROR) !!}</script>
    <script src="{{ asset('practica/review.js') }}" defer></script>
@endsection
