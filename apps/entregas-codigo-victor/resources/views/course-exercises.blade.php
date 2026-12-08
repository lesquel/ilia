@extends('layout')
@section('title',$course->title)
@section('content')
<a class="back-link" href="{{ route('module.dashboard') }}">@include('partials.icon',['name'=>'back']) Volver a mis cursos</a>
<section class="course-banner tone-{{ $course->tone }}"><div><span class="course-chip">{{ $instructor ? 'Espacio del instructor' : 'Ejercicios de código' }}</span><h1>{{ $course->title }}</h1><p>{{ $course->total }} {{ $course->total===1 ? 'tarea' : 'tareas' }} · Ordenadas por fecha de vencimiento</p></div><span class="course-banner-icon">@include('partials.icon',['name'=>$instructor ? 'board' : 'code'])</span></section>
@if(session('success'))<p class="notice" role="status">{{ session('success') }}</p>@endif
<div class="section-heading"><h2>Tu recorrido de ejercicios</h2>@if($instructor)<a class="secondary" href="{{ route('module.task.create',['curso'=>$course->key]) }}">@include('partials.icon',['name'=>'plus']) Agregar tarea</a>@else<span class="hint">{{ $course->done }} de {{ $course->total }} entregadas</span>@endif</div>
@if(($course->category ?? null) === 'programacion' || str_contains(strtolower($course->title), 'python'))
<p class="hint">Categoría: <strong>Programación</strong></p>
@endif
<ol class="course-task-list" aria-label="Tareas del curso">
@forelse($course->tasks as $task)
@php($dateValue=$task->timeline_due_at ?? $task->due_at)
@php($date=$dateValue ? \Carbon\CarbonImmutable::parse($dateValue,'UTC')->setTimezone(config('agenda.timezone')) : null)
<li class="course-task-item"><span class="task-number">{{ $task->task_number }}</span><article class="course-task-body"><div class="row"><p class="eyebrow">Tarea {{ $task->task_number }}</p><span class="language-tag">{{ ucfirst($task->language) }}</span></div><h3>{{ $task->title }}</h3><p class="task-description">{{ str($task->instructions)->limit(170) }}</p><div class="task-meta"><span>@include('partials.icon',['name'=>'calendar']) {{ $date ? $date->format('d/m/Y · H:i') : 'Sin fecha límite' }}</span>@if($instructor)<span>{{ $task->submission_count }} {{ $task->submission_count==1 ? 'entrega' : 'entregas' }}</span>@else<span @class(['agenda-badge','agenda-done'=>$task->entregada && empty($task->a_corregir),'agenda-late'=>!empty($task->a_corregir) || $task->atrasada])>{{ !empty($task->a_corregir) ? 'A corregir' : ($task->entregada ? 'Entregada' : ($task->atrasada ? 'Atrasada' : 'Pendiente')) }}</span>@endif</div></article><a class="task-open" aria-label="{{ $instructor ? 'Ver' : (!empty($task->a_corregir) ? 'Corregir' : 'Resolver') }} tarea {{ $task->task_number }}: {{ $task->title }}" href="{{ route($instructor ? 'module.instructor.exercise' : 'module.exercise',$task->id) }}">{{ $instructor ? 'Ver tarea' : (!empty($task->a_corregir) ? 'Corregir' : 'Resolver') }} @include('partials.icon',['name'=>'arrow'])</a></li>
@empty
<li class="card empty-courses"><h3>Este curso todavía no tiene tareas</h3><p>Usa Agregar tarea para preparar el primer ejercicio de código.</p></li>
@endforelse
</ol>
@if(isset($taskPages) && $taskPages->hasPages())
<nav class="pagination" aria-label="Páginas de tareas">
    @foreach($taskPages->getUrlRange(1, $taskPages->lastPage()) as $page => $url)
        <a href="{{ $url }}" @class(['is-active' => $page === $taskPages->currentPage()])>{{ $page }}</a>
    @endforeach
</nav>
@endif
@endsection
