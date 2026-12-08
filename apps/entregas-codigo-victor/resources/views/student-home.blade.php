@extends('layout')
@section('title','Mis ejercicios')
@section('content')
@php
    $pendingRevise = collect($exercises ?? [])->filter(fn ($t) => !empty($t->a_corregir))->values();
@endphp
<section class="workspace-heading"><div><p class="eyebrow">Mi espacio · {{ $studentName }}</p><h1>Tus cursos, ahora con código.</h1><p>Elige un curso y continúa con sus ejercicios.</p></div><span class="heading-emblem">@include('partials.icon',['name'=>'code'])</span></section>

@if($pendingRevise->isNotEmpty() || ($notifications ?? collect())->isNotEmpty())
<section class="card" aria-labelledby="notes-heading">
    <div class="section-heading">
        <h2 id="notes-heading">Debes corregir</h2>
        <span class="hint">Notas del instructor</span>
    </div>
    @if($pendingRevise->isNotEmpty())
        @foreach($pendingRevise as $task)
            @php($left = max(0, app(\App\Services\IntentosTarea::class)->limite($task) - (int) ($task->submission_count ?? 0)))
            <article class="row item submission-row is-unread">
                <div class="submission-meta">
                    <h3>{{ $task->title }}</h3>
                    <p>
                        @if($left > 0)
                            El instructor pidió corrección. Puedes editar el código o subir otro archivo. Te quedan {{ $left }} {{ $left === 1 ? 'intento' : 'intentos' }}.
                        @else
                            El instructor pidió corrección, pero ya usaste los {{ app(\App\Services\IntentosTarea::class)->limite($task) }} intentos.
                        @endif
                    </p>
                </div>
                <a class="secondary" href="{{ route('module.exercise', $task->id) }}">
                    {{ $left > 0 ? 'Corregir ahora' : 'Ver feedback' }}
                </a>
            </article>
        @endforeach
    @else
        @foreach($notifications as $note)
            <article class="row item submission-row @if(!$note->read_at) is-unread @endif">
                <div class="submission-meta">
                    <h3>{{ $note->title }}</h3>
                    <p>{{ $note->body }}</p>
                </div>
                <a class="secondary" href="{{ route('module.exercise', $note->exercise_id) }}">
                    {{ $note->kind === 'grade_revise' ? 'Corregir ahora' : 'Ver tarea' }}
                </a>
            </article>
        @endforeach
    @endif
</section>
@endif

@include('partials.filters')
<div class="section-heading"><h2>Mis cursos de ejercicios</h2><span class="hint">{{ $courses->count() }} {{ $courses->count()===1 ? 'curso' : 'cursos' }}</span></div>
@include('partials.course-cards',['instructor'=>false])
@endsection
