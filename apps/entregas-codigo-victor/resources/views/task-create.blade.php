@extends('layout')
@section('title','Agregar tarea')
@section('content')
<a class="back-link" href="{{ route('module.dashboard') }}">@include('partials.icon',['name'=>'back']) Volver a mis cursos</a>
<section class="workspace-heading"><div><p class="eyebrow">Espacio del instructor</p><h1>Una nueva tarea.</h1><p>Conecta el curso, la consigna y la fecha en un solo lugar.</p></div><span class="heading-emblem">@include('partials.icon',['name'=>'board'])</span></section>
@if($errors->any())<div class="notice error" role="alert">{{ $errors->first() }}</div>@endif
<form action="{{ route('module.exercises') }}" method="POST" class="create-task-page" data-task-form>
@csrf<input type="hidden" name="agenda_form" value="1"><input type="hidden" name="form_context" value="course-page">
<section class="card task-details"><p class="eyebrow">01 · La actividad</p><div class="field"><label for="title">Título de la tarea</label><input id="title" name="title" required maxlength="150" placeholder="Por ejemplo: una función que sume una lista" value="{{ old('title') }}"></div><div class="field"><label for="instructions">¿Qué deben resolver?</label><textarea id="instructions" name="instructions" required maxlength="4000" rows="9" placeholder="Explica el objetivo, las instrucciones y qué esperas recibir.">{{ old('instructions') }}</textarea><span class="hint">Una consigna clara ayuda a empezar.</span></div></section>
<section class="card task-settings"><p class="eyebrow">02 · Curso y entrega</p><div class="field"><label for="ilia-course">Curso</label>
@if(auth()->user()->ilia_user_id)
<select id="ilia-course" name="ilia_course_id" required data-courses-url="{{ route('module.agenda.courses') }}" data-selected="{{ old('ilia_course_id',$selectedCourse) }}"><option value="">Cargando cursos…</option></select><p class="hint" data-courses-message role="status"></p><button type="button" class="secondary" data-retry-courses>Volver a cargar cursos</button><a class="hint" href="{{ rtrim(config('practica.ilia_origin'),'/') }}/instructor" target="_blank" rel="noopener">Gestionar cursos en ILIA ↗</a>
@else<p class="hint">Acceso de práctica: se guardará en Ejercicios generales.</p>@endif
</div><div class="field"><label for="language">Lenguaje</label><select id="language" name="language">@foreach(['python'=>'Python','javascript'=>'JavaScript','php'=>'PHP'] as $value=>$label)<option value="{{ $value }}" @selected(old('language','python')===$value)>{{ $label }}</option>@endforeach</select></div><div class="field"><label for="due_at">Fecha límite</label><input id="due_at" name="due_at" type="datetime-local" required value="{{ old('due_at') }}"><span class="hint">Hora de Ecuador continental (UTC−5).</span></div><p class="hint">La publicación se procesa en segundo plano. Puedes seguir trabajando mientras se actualiza la agenda.</p></section>
<div class="form-page-actions"><a class="secondary" href="{{ route('module.dashboard') }}">Cancelar</a><button type="submit" data-create-task>@include('partials.icon',['name'=>'plus']) Crear tarea</button></div>
</form>
<script src="{{ asset('practica/agenda.js') }}" defer></script>
@endsection
