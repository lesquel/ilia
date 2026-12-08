@extends('layout')
@section('title', $exercise->title)
@section('content')
    <link rel="stylesheet" href="{{ asset('practica/reportes.css') }}">
    <a class="back-link" href="{{ route('module.course', ['course'=>app(\App\Services\CursosEjercicios::class)->clave($exercise)]) }}">← Volver al curso</a>
    <div class="row">
        <h1>{{ $exercise->title }}</h1>
        <span class="tag">{{ ['python' => 'Python', 'javascript' => 'JavaScript', 'php' => 'PHP'][$exercise->language] }}</span>
    </div>

    <section class="card" aria-labelledby="instructions-heading">
        <h2 id="instructions-heading">Consigna</h2>
        <p class="preserve">{{ $exercise->instructions }}</p>
    </section>


    <link rel="stylesheet" href="{{ asset('practica/agenda.css') }}">
    @if (session('success'))<p class="notice" role="status">{{ session('success') }}</p>@endif
    @if ($errors->any())<p class="notice error" role="alert">{{ $errors->first() }}</p>@endif
    <section class="card">
        <h2>Curso y vencimiento</h2><p>{{ $exercise->course_title ?? 'Sin curso asignado · Tarea anterior' }}</p>
        <form method="POST" action="{{ route('module.agenda.date', $exercise->id) }}" class="agenda-deadline-form">
            @csrf<label>Fecha límite · Ecuador
                <input type="datetime-local" name="due_at" value="{{ $exercise->due_at ? \Carbon\CarbonImmutable::parse($exercise->due_at, 'UTC')->setTimezone(config('agenda.timezone'))->format('Y-m-d\TH:i') : '' }}">
            </label><button type="submit">Guardar fecha</button>
        </form><p class="hint">Deja la fecha vacía para quitar el vencimiento. Los cambios se distribuyen a la agenda.</p>
    </section>
    <section class="card" aria-labelledby="submissions-heading">
        <h2 id="submissions-heading">Entregas recibidas</h2>
        @forelse ($submissions as $submission)
            @php
                $correo = $submission->ilia_email ?: $submission->email;
                $band = $submission->ai_band ?? null;
                $bandLabel = ['low' => 'Bajo', 'medium' => 'Medio', 'high' => 'Alto'][$band] ?? 'Sin señal';
            @endphp
            <article class="row item submission-row">
                <div class="semaforo semaforo-sm" data-band="{{ $band ?? 'none' }}" role="img" aria-label="Riesgo {{ $bandLabel }}">
                    <span class="luz luz-high @if($band==='high') is-on @endif"></span>
                    <span class="luz luz-medium @if($band==='medium') is-on @endif"></span>
                    <span class="luz luz-low @if($band==='low') is-on @endif"></span>
                </div>
                <div class="submission-meta">
                    <h3>{{ $submission->name }}</h3>
                    <p class="hint">{{ $correo }}</p>
                    <p>
                        Entrega #{{ $submission->id }}
                        · riesgo {{ $bandLabel }}
                        @if($submission->grade_score)
                            · nota {{ $submission->grade_score }}/5
                            · {{ $submission->grade_decision === 'approved' ? 'aprobada' : 'a corregir' }}
                        @else
                            · <strong>sin calificar</strong>
                        @endif
                    </p>
                </div>
                <a class="secondary" href="{{ route('module.review', $submission->id) }}">{{ $submission->grade_score ? 'Ver / cambiar nota' : 'Revisar y calificar' }}</a>
            </article>
        @empty
            <p>Todavía no hay entregas para esta tarea.</p>
        @endforelse
        @if(method_exists($submissions, 'hasPages') && $submissions->hasPages())
        <nav class="pagination" aria-label="Páginas de entregas">
            @foreach($submissions->getUrlRange(1, $submissions->lastPage()) as $page => $url)
                <a href="{{ $url }}" @class(['is-active' => $page === $submissions->currentPage()])>{{ $page }}</a>
            @endforeach
        </nav>
        @endif
    </section>
    <section class="card reports-card" aria-labelledby="reports-heading"
        id="reportes-panel" data-exercise-id="{{ $exercise->id }}"
        data-create-url="{{ route('module.reports.store') }}"
        data-list-url="{{ route('module.reports.index', $exercise->id) }}">
        <div class="row">
            <div>
                <h2 id="reports-heading">Reportes de entregas</h2>
                <p>Descarga un resumen de las entregas de esta tarea para revisarlo en Excel.</p>
            </div>
            <button type="button" id="generar-reporte">Generar reporte</button>
        </div>
        <p class="hint">Incluye una fila por entrega: estudiante, fecha, versiones, pegados y uso de IA declarado.
            El reporte se prepara en segundo plano; puedes seguir revisando los trabajos.</p>
        <p id="reportes-mensaje" role="status" aria-live="polite"></p>
        <div class="row">
            <h3>Reportes recientes</h3>
            <button type="button" class="secondary" id="actualizar-reportes">Actualizar</button>
        </div>
        <ul id="reportes-lista" class="reports-list" aria-label="Reportes recientes">
            <li class="hint">Cargando reportes…</li>
        </ul>
    </section>
    <script src="{{ asset('practica/reportes.js') }}" defer></script>
@endsection
