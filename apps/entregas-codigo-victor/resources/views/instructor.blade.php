@extends('layout')
@section('title','Mis tareas por curso')
@section('content')
<section class="workspace-heading"><div><p class="eyebrow">Mi espacio · {{ $instructorName }}</p><h1>Enseña con cada ejercicio.</h1><p>Organiza tus tareas por curso y acompaña las entregas.</p></div><a class="primary-link" href="{{ route('module.task.create') }}">@include('partials.icon',['name'=>'plus']) Agregar tarea</a></section>
@if(session('success'))<p class="notice" role="status">{{ session('success') }}</p>@endif

@if(($recentSubmissions ?? collect())->isNotEmpty())
<section class="card" aria-labelledby="recent-heading">
    <div class="section-heading">
        <h2 id="recent-heading">Últimas entregas</h2>
        <span class="hint">De todas tus tareas</span>
    </div>
    @foreach($recentSubmissions as $item)
        @php
            $correo = $item->student_ilia_email ?: $item->student_email;
            $band = $item->ai_band ?? null;
            $bandLabel = ['low' => 'Bajo', 'medium' => 'Medio', 'high' => 'Alto'][$band] ?? 'Sin señal';
        @endphp
        <article class="row item submission-row">
            <div class="semaforo semaforo-sm" data-band="{{ $band ?? 'none' }}" role="img" aria-label="Riesgo {{ $bandLabel }}">
                <span class="luz luz-high @if($band==='high') is-on @endif"></span>
                <span class="luz luz-medium @if($band==='medium') is-on @endif"></span>
                <span class="luz luz-low @if($band==='low') is-on @endif"></span>
            </div>
            <div class="submission-meta">
                <h3>{{ $item->student_name }}</h3>
                <p class="hint">{{ $correo }}</p>
                <p>
                    {{ $item->exercise_title }} · entrega #{{ $item->id }} · riesgo {{ $bandLabel }}
                    @if($item->grade_score)
                        · nota {{ $item->grade_score }}/5
                    @else
                        · <strong>sin calificar</strong>
                    @endif
                </p>
            </div>
            <a class="secondary" href="{{ route('module.review', $item->id) }}">Revisar</a>
        </article>
    @endforeach
</section>
@endif

<div class="section-heading"><h2>Mis tareas por curso</h2><span class="hint">{{ $courses->count() }} {{ $courses->count()===1 ? 'curso' : 'cursos' }}</span></div>
@include('partials.course-cards',['instructor'=>true])
@endsection
