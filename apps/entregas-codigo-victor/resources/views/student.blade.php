@extends('layout')
@section('title','Resolver tarea')
@section('content')
@php($current = $course?->tasks->firstWhere('id',$exercise->id))
<a class="back-link" href="{{ $course ? route('module.course',['course'=>$course->key]) : route('module.dashboard') }}">@include('partials.icon',['name'=>'back']) Volver al curso</a>
<div class="learning-layout">
<aside class="learning-sidebar card"><p class="eyebrow">Ejercicios del curso</p><h2>{{ $course?->title ?? $exercise->course_title ?? 'Ejercicios generales' }}</h2>
@if($course)<p class="hint">{{ $course->done }} de {{ $course->total }} entregados</p><ol class="lesson-outline">@foreach($course->tasks as $task)<li><a href="{{ route('module.exercise',$task->id) }}" @class(['outline-link','is-current'=>$task->id===$exercise->id]) @if($task->id===$exercise->id) aria-current="page" @endif><span class="outline-number">@if($task->entregada)@include('partials.icon',['name'=>'check'])@else{{ $task->task_number }}@endif</span><span><small>Tarea {{ $task->task_number }}</small><strong>{{ $task->title }}</strong></span></a></li>@endforeach</ol>@endif
</aside>
<div class="learning-main"><header class="exercise-heading"><p class="eyebrow">{{ $current ? 'Tarea '.$current->task_number : 'Ejercicio de código' }}</p><h1>{{ $exercise->title }}</h1><div class="task-meta"><span class="language-tag">{{ ucfirst($exercise->language) }}</span><span>@include('partials.icon',['name'=>'calendar']) {{ $exercise->due_at ? \Carbon\CarbonImmutable::parse($exercise->due_at,'UTC')->setTimezone(config('agenda.timezone'))->format('d/m/Y · H:i') : 'Sin fecha límite' }}</span></div></header>
<section class="card instructions-card"><div class="section-heading"><h2>El reto</h2><span class="hint">Lee antes de empezar</span></div><p class="preserve">{{ $exercise->instructions }}</p></section>
<section class="card editor-card"><div class="section-heading"><h2>Tu solución</h2><span class="language-tag">@include('partials.icon',['name'=>'code']) {{ ucfirst($exercise->language) }}</span></div>
<form class="editor" action="{{ route('module.submit') }}" method="POST" data-exercise="{{ $exercise->id }}" data-language="{{ $exercise->language }}">
<label for="code-{{ $exercise->id }}" class="sr-only">Código de la solución</label><textarea class="code-input" id="code-{{ $exercise->id }}" name="code" required maxlength="10000" spellcheck="false" rows="15" placeholder="Escribe tu solución aquí…"></textarea>
<div class="editor-status"><span data-steps>0 pasos · 0 pegados</span><span>Se registra el historial de esta entrega.</span></div>
<div class="submission-declaration"><label for="ai-{{ $exercise->id }}">¿Cómo usaste IA?</label><select id="ai-{{ $exercise->id }}" name="ai_usage" required><option value="">Selecciona una opción</option><option value="none">No utilicé IA</option><option value="consultation">Consulté dudas</option><option value="generation">Usé IA para generar código</option></select></div>
<div class="row actions"><button type="submit">Entregar código @include('partials.icon',['name'=>'arrow'])</button><p role="status" aria-live="polite" data-result></p></div>
</form></section></div></div>
<script src="{{ asset('practica/editor.js') }}" defer></script>
@endsection
