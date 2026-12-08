@extends('layout')
@section('title','Mis tareas por curso')
@section('content')
<section class="workspace-heading"><div><p class="eyebrow">Mi espacio · {{ $instructorName }}</p><h1>Enseña con cada ejercicio.</h1><p>Organiza tus tareas por curso y acompaña las entregas.</p></div><a class="primary-link" href="{{ route('module.task.create') }}">@include('partials.icon',['name'=>'plus']) Agregar tarea</a></section>
@if(session('success'))<p class="notice" role="status">{{ session('success') }}</p>@endif

<div class="section-heading"><h2>Mis tareas por curso</h2><span class="hint">{{ $courses->count() }} {{ $courses->count()===1 ? 'curso' : 'cursos' }}</span></div>
@include('partials.course-cards',['instructor'=>true])
@endsection
