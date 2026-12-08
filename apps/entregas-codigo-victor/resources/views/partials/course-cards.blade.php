@php
    $cursosSvc = app(\App\Services\CursosEjercicios::class);
    $porCategoria = collect($courses)->groupBy(fn ($c) => $c->category ?? $cursosSvc->categoria($c));
    $orden = ['programacion', 'otros'];
@endphp
@forelse($orden as $catKey)
    @php $grupo = $porCategoria->get($catKey, collect()); @endphp
    @if($grupo->isNotEmpty())
        <div class="section-heading category-heading">
            <h2>{{ $cursosSvc->etiquetaCategoria($catKey) }}</h2>
            <span class="hint">{{ $grupo->count() }} {{ $grupo->count() === 1 ? 'curso' : 'cursos' }}</span>
        </div>
        <div class="course-grid">
            @foreach($grupo as $course)
                <a class="course-tile tone-{{ $course->tone }}" href="{{ route('module.course', ['course'=>$course->key]) }}">
                    <div class="course-tile-head"><span class="course-initial">@if($instructor)@include('partials.icon',['name'=>'board'])@else{{ $course->initial }}@endif</span><div><h3>{{ $course->title }}</h3><p>{{ $course->total }} {{ $course->total===1 ? 'ejercicio de código' : 'ejercicios de código' }}</p></div><span class="course-tile-arrow">@include('partials.icon',['name'=>'arrow'])</span></div>
                    @if(!$instructor)
                    <div class="course-progress" role="progressbar" aria-label="Ejercicios entregados" aria-valuenow="{{ $course->done }}" aria-valuemin="0" aria-valuemax="{{ $course->total }}"><span style="width:{{ $course->percent }}%"></span></div>
                    <div class="course-tile-foot"><span>{{ $course->done }} de {{ $course->total }} entregados</span><strong>{{ $course->percent }} %</strong></div>
                    @else
                    <div class="course-tile-foot"><span>{{ $course->submissions }} {{ $course->submissions===1 ? 'entrega' : 'entregas' }}</span><strong>{{ $course->total ? 'Ver tareas' : 'Agregar primera tarea' }}</strong></div>
                    @endif
                    @if(!$instructor)<div class="course-status-preview">@if(($course->to_revise ?? 0) > 0)<span class="agenda-badge agenda-late">A corregir: {{ $course->to_revise }}</span>@endif @if($course->done > 0)<span class="agenda-badge agenda-done">Entregada: {{ $course->done }}</span>@endif @if($course->done < $course->total)<span class="agenda-badge">Pendiente: {{ $course->total-$course->done }}</span>@endif @if($course->tasks->where('atrasada',true)->count())<span class="agenda-badge agenda-late">Atrasada: {{ $course->tasks->where('atrasada',true)->count() }}</span>@endif</div>@endif
                    <p class="course-preview">{{ $course->total ? $course->tasks->take(2)->pluck('title')->join(' · ') : 'Este curso todavía no tiene ejercicios de código.' }}</p>
                </a>
            @endforeach
        </div>
    @endif
@empty
@endforelse
@if(collect($courses)->isEmpty())
<section class="card empty-courses"><span class="empty-icon">@include('partials.icon',['name'=>'code'])</span><h3>No hay ejercicios para mostrar</h3><p>{{ $instructor ? 'No hay cursos disponibles para esta cuenta. Revisa tus cursos en ILIA.' : 'Prueba otros filtros. Las tareas aparecen al procesar su publicación y según tus cursos disponibles.' }}</p></section>
@endif
