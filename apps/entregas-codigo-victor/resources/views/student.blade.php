@extends('layout')
@section('title','Resolver tarea')
@section('content')
@php($current = $course?->tasks->firstWhere('id',$exercise->id))
@php($locked = !empty($awaitingReview) || (!empty($grade) && $grade->decision === 'approved') || empty($canResubmit) && ($attemptsUsed ?? 0) > 0)
<a class="back-link" href="{{ $course ? route('module.course',['course'=>$course->key]) : route('module.dashboard') }}">@include('partials.icon',['name'=>'back']) Volver al curso</a>
<div class="learning-layout">
<aside class="learning-sidebar card"><p class="eyebrow">Ejercicios del curso</p><h2>{{ $course?->title ?? $exercise->course_title ?? 'Ejercicios generales' }}</h2>
@if($course)<p class="hint">{{ $course->done }} de {{ $course->total }} entregados</p><ol class="lesson-outline">@foreach($course->tasks as $task)<li><a href="{{ route('module.exercise',$task->id) }}" @class(['outline-link','is-current'=>$task->id===$exercise->id]) @if($task->id===$exercise->id) aria-current="page" @endif><span class="outline-number">@if($task->entregada)@include('partials.icon',['name'=>'check'])@else{{ $task->task_number }}@endif</span><span><small>Tarea {{ $task->task_number }}</small><strong>{{ $task->title }}</strong></span></a></li>@endforeach</ol>@endif
</aside>
<div class="learning-main"><header class="exercise-heading"><p class="eyebrow">{{ $current ? 'Tarea '.$current->task_number : 'Ejercicio de código' }}</p><h1>{{ $exercise->title }}</h1><div class="task-meta"><span class="language-tag">{{ ucfirst($exercise->language) }}</span><span>@include('partials.icon',['name'=>'calendar']) {{ $exercise->due_at ? \Carbon\CarbonImmutable::parse($exercise->due_at,'UTC')->setTimezone(config('agenda.timezone'))->format('d/m/Y · H:i') : 'Sin fecha límite' }}</span><span class="language-tag">Intentos {{ $attemptsUsed ?? 0 }} / {{ $maxAttempts }}</span></div></header>

@if(!empty($grade) && $grade->decision === 'revise' && !empty($canResubmit))
<section class="card student-grade-card" role="status" aria-live="polite">
    <div class="section-heading">
        <h2>Debes corregir</h2>
        <span class="language-tag">A corregir · {{ $grade->score }}/5</span>
    </div>
    <p>El instructor pidió corrección en la entrega #{{ $gradedSubmissionId }}. Puedes <strong>editar el código</strong> o <strong>subir otro archivo</strong> y mandarlo otra vez a revisión. Te quedan <strong>{{ $attemptsLeft }}</strong> {{ $attemptsLeft === 1 ? 'intento' : 'intentos' }}.</p>
    @if($grade->note)
        <p class="preserve"><strong>Comentario:</strong> {{ $grade->note }}</p>
    @endif
</section>
@elseif(!empty($grade) && $grade->decision === 'approved')
<section class="card student-grade-card" role="status" aria-live="polite">
    <div class="section-heading">
        <h2>Feedback del instructor</h2>
        <span class="language-tag">Aprobada</span>
    </div>
    <p class="grade-value">{{ $grade->score }} / 5</p>
    <p>Tu entrega #{{ $gradedSubmissionId }} fue aprobada.</p>
    @if($grade->note)
        <p class="preserve"><strong>Comentario:</strong> {{ $grade->note }}</p>
    @endif
</section>
@elseif(!empty($awaitingReview))
<section class="card student-grade-card" role="status">
    <div class="section-heading"><h2>En revisión</h2><span class="language-tag">Espera</span></div>
    <p>Ya enviaste la entrega #{{ $gradedSubmissionId }}. Cuando el instructor la califique podrás corregirla (si pide cambios) o verás la nota. Intentos usados: {{ $attemptsUsed }} / {{ $maxAttempts }}.</p>
</section>
@elseif(($attemptsLeft ?? $maxAttempts) === 0)
<section class="card student-grade-card" role="status">
    <div class="section-heading"><h2>Sin intentos</h2></div>
    <p>Ya usaste los {{ $maxAttempts }} intentos de esta tarea.</p>
</section>
@endif

<section class="card instructions-card" id="exercise-brief" data-enunciado="1"><div class="section-heading"><h2>El reto</h2><span class="hint">Lee antes de empezar</span></div><p class="preserve" data-enunciado-text>{{ $exercise->instructions }}</p><p class="screen-mark" aria-hidden="true">{{ auth()->user()->name }} · {{ substr((string) auth()->user()->id, -4) }}</p></section>
<section class="card attempts-card" aria-labelledby="my-attempts-heading">
<div class="section-heading"><div><h2 id="my-attempts-heading">Mis intentos</h2><p class="hint">{{ $attemptsUsed }} de {{ $maxAttempts }} utilizados. Cada intento conserva su código e historial.</p></div>
@if($canResubmit && !$startAttempt)<a class="primary-link" href="{{ route('module.exercise', ['id'=>$exercise->id,'nuevo'=>1]) }}#editor">{{ $attemptsUsed ? 'Realizar otro intento' : 'Comenzar primer intento' }}</a>@endif</div>
@forelse($attempts as $attempt)
<article class="attempt-row"><div><h3>Intento {{ $attempt->attempt_number ?? (($attempts->firstItem() ?? 1)+$loop->index) }}</h3><p class="hint">{{ \Carbon\CarbonImmutable::parse($attempt->submitted_at,'UTC')->setTimezone(config('agenda.timezone'))->format('d/m/Y H:i') }} · {{ $attempt->grade_decision==='approved' ? 'Aprobado' : ($attempt->grade_decision==='revise' ? 'Requiere corrección' : 'En revisión') }}@if($attempt->grade_score !== null) · {{ $attempt->grade_score }}/5 @endif</p></div><a class="secondary" href="{{ route('module.student.attempt',['id'=>$exercise->id,'submissionId'=>$attempt->id]) }}">Ver mi intento</a></article>
@empty<p>Todavía no has enviado una solución.</p>@endforelse
@include('partials.attempt-pagination',['pages'=>$attempts])
</section>
@if($startAttempt)
<div class="section-heading"><h2>Intento {{ $attemptsUsed+1 }}</h2><a class="back-link" href="{{ route('module.exercise',$exercise->id) }}">Volver a mis intentos</a></div>
<section class="card editor-card" id="editor"><div class="section-heading"><h2>Tu solución</h2><span class="language-tag">@include('partials.icon',['name'=>'code']) {{ ucfirst($exercise->language) }}</span></div>
<form
    class="editor"
    action="{{ route('module.submit') }}"
    method="POST"
    data-exercise="{{ $exercise->id }}"
    data-language="{{ $exercise->language }}"
    data-can-resubmit="{{ !empty($canResubmit) ? '1' : '0' }}"
    data-attempts-left="{{ $attemptsLeft }}"
    data-awaiting="{{ !empty($awaitingReview) ? '1' : '0' }}"
>
<div class="editor-toolbar">
    @if($hasPublicTests)
    <button type="button" class="secondary" data-run @disabled($locked && empty($canResubmit))>Ejecutar tests públicos</button>
    @else<p class="hint">El instructor revisará y calificará tu solución.</p>@endif
    <label class="secondary upload-btn @if($locked && empty($canResubmit)) is-disabled @endif">Subir archivo
        <input type="file" data-upload accept=".py,.js,.php,.txt,.zip,text/plain,application/zip" hidden @disabled($locked && empty($canResubmit))>
    </label>
    <span class="hint">
        @if(!empty($canResubmit) && !empty($grade) && $grade->decision === 'revise')
            Corrige escribiendo o subiendo un archivo nuevo, luego entrega otra vez.
        @else
            Prueba o sube .py / .js / .php / .zip. Máximo {{ $maxAttempts }} {{ $maxAttempts===1 ? 'entrega' : 'entregas' }}.
        @endif
    </span>
    <p role="status" aria-live="polite" data-result></p>
</div>
<label for="code-{{ $exercise->id }}" class="sr-only">Código de la solución</label>
<textarea
    class="code-input"
    id="code-{{ $exercise->id }}"
    name="code"
    required
    maxlength="10000"
    spellcheck="false"
    rows="15"
    placeholder="Escribe tu solución aquí…"
    @if($locked && empty($canResubmit)) readonly @endif
>{{ old('code', $lastCode ?? '') }}</textarea>
<pre class="run-out" data-run-out hidden></pre>
<p class="scan-out" data-scan-out hidden></p>
<div class="editor-status"><span data-steps>0 pasos · 0 pegados</span><span>Se registra el historial de esta entrega · {{ $attemptsUsed ?? 0 }}/{{ $maxAttempts }} intentos</span></div>
<div class="submission-declaration"><label for="ai-{{ $exercise->id }}">¿Cómo usaste IA?</label><select id="ai-{{ $exercise->id }}" name="ai_usage" required @disabled($locked && empty($canResubmit))><option value="">Selecciona una opción</option><option value="none">No utilicé IA</option><option value="consultation">Consulté dudas</option><option value="generation">Usé IA para generar código</option></select></div>
<div class="row actions">
    <a class="secondary" href="{{ route('module.exercise',$exercise->id) }}" data-attempts-link hidden>Ver mis intentos</a>
    @if(!empty($canResubmit))
        <button type="submit">{{ ($attemptsUsed ?? 0) > 0 ? 'Volver a entregar' : 'Entregar código' }} @include('partials.icon',['name'=>'arrow'])</button>
    @elseif(!empty($awaitingReview))
        <button type="button" class="secondary" disabled>En revisión</button>
    @elseif(!empty($grade) && $grade->decision === 'approved')
        <button type="button" class="secondary" disabled>Aprobada</button>
    @else
        <button type="button" class="secondary" disabled>Sin intentos</button>
    @endif
</div>
<div data-explain hidden>
    <label>Cuéntanos en pocas frases qué hace tu solución
        <textarea name="explanation" maxlength="1000" rows="3" placeholder="Ej.: La función recorre la lista y acumula la suma…"></textarea>
    </label>
    <p class="hint">Mínimo 10 caracteres.</p>
    <button type="button" data-save-explain>Guardar explicación</button>
    <p role="status" aria-live="polite" data-explain-status hidden></p>
</div>
</form></section>
@endif
</div></div>
<script>
document.addEventListener('visibilitychange', () => {
  document.getElementById('exercise-brief')?.classList.toggle('is-blurred', document.hidden);
});
</script>
<script src="{{ asset('practica/editor.js') }}" defer></script>
@endsection
