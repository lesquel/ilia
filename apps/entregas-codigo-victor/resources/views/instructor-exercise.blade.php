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
    <section class="card"><h2>Intentos permitidos</h2>
        <form action="{{ route('module.attempts.limit',$exercise->id) }}" method="POST" class="attempt-limit-form">@csrf
            <label for="max_attempts">Máximo por estudiante</label><select id="max_attempts" name="max_attempts">@foreach(range(1,5) as $limit)<option value="{{ $limit }}" @selected((int) $exercise->max_attempts===$limit)>{{ $limit }} {{ $limit===1 ? 'intento' : 'intentos' }}</option>@endforeach</select><button type="submit">Guardar límite</button>
        </form><p class="hint">No se puede reducir por debajo de los intentos ya realizados. Las entregas anteriores se conservan.</p>
    </section>
    <section class="card" aria-labelledby="submissions-heading">
        <h2 id="submissions-heading">Estudiantes con entregas</h2>
        <form method="GET" action="{{ route('module.instructor.exercise',$exercise->id) }}" class="attempt-search"><label for="student-search" class="sr-only">Buscar estudiante por nombre o correo</label><input id="student-search" name="q" type="search" maxlength="120" value="{{ $q }}" placeholder="Buscar estudiante por nombre o correo"><button type="submit">Buscar</button><a class="secondary" href="{{ route('module.instructor.exercise',$exercise->id) }}">Restablecer</a></form>
        @forelse($students as $student)
        <article class="attempt-row"><div><h3>{{ $student->name }}</h3><p class="hint">{{ $student->ilia_email ?: $student->email }}</p><p>{{ $student->attempts_count }} {{ (int) $student->attempts_count===1 ? 'intento' : 'intentos' }}</p></div><a class="secondary" @if($selectedStudent?->id==$student->id) aria-current="true" @endif href="{{ route('module.instructor.exercise',['id'=>$exercise->id,'student'=>$student->id]) }}#student-attempts">Ver intentos</a></article>
        @empty<p>{{ $q!=='' ? 'No hay estudiantes con entregas que coincidan con la búsqueda.' : 'Todavía no hay entregas para esta tarea.' }}</p>@endforelse
        @include('partials.attempt-pagination',['pages'=>$students])
    </section>
    @if($selectedStudent)
    <section class="card" id="student-attempts"><div class="section-heading"><div><p class="eyebrow">Intentos del estudiante</p><h2>{{ $selectedStudent->name }}</h2><p class="hint">{{ $selectedStudent->ilia_email ?: $selectedStudent->email }}</p></div><a class="secondary" href="{{ route('module.instructor.exercise',$exercise->id) }}">Volver a estudiantes</a></div>
        @foreach($submissions as $submission)
            @php
                $band=$submission->ai_band;
                $bandLabel=['low'=>'Bajo','medium'=>'Medio','high'=>'Alto'][$band] ?? 'Sin señal';
            @endphp
            <article class="row item submission-row">
                <div class="semaforo semaforo-sm" data-band="{{ $band ?? 'none' }}" role="img" aria-label="Señales para revisión: {{ $bandLabel }}"><span class="luz luz-high @if($band==='high') is-on @endif"></span><span class="luz luz-medium @if($band==='medium') is-on @endif"></span><span class="luz luz-low @if($band==='low') is-on @endif"></span></div>
                <div class="submission-meta"><h3>Intento {{ $submission->attempt_number ?? (($submissions->firstItem() ?? 1)+$loop->index) }}</h3><p class="hint">{{ \Carbon\CarbonImmutable::parse($submission->submitted_at,'UTC')->setTimezone(config('agenda.timezone'))->format('d/m/Y H:i') }}</p><p>Entrega #{{ $submission->id }} · señales {{ $bandLabel }}@if($submission->grade_score !== null) · nota {{ $submission->grade_score }}/5 · {{ $submission->grade_decision==='approved' ? 'aprobada' : 'a corregir' }}@else · sin calificar @endif</p></div>
                <a class="secondary" href="{{ route('module.review',$submission->id) }}">{{ $submission->grade_score !== null ? 'Ver / cambiar nota' : 'Revisar y calificar' }}</a>
            </article>
        @endforeach
        @include('partials.attempt-pagination',['pages'=>$submissions])
    </section>
    @else
    <p class="hint">Selecciona un estudiante para revisar sus intentos por separado.</p>
    @endif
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
