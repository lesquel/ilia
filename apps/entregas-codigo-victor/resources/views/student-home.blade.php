@extends('layout')
@section('title','Mis ejercicios')
@section('content')
<section class="workspace-heading"><div><p class="eyebrow">Mi espacio · {{ $studentName }}</p><h1>Tus cursos, ahora con código.</h1><p>Elige un curso y continúa con sus ejercicios.</p></div><span class="heading-emblem">@include('partials.icon',['name'=>'code'])</span></section>
@include('partials.filters')
<div class="section-heading"><h2>Mis cursos de ejercicios</h2><span class="hint">{{ $courses->count() }} {{ $courses->count()===1 ? 'curso' : 'cursos' }}</span></div>
@include('partials.course-cards',['instructor'=>false])
@endsection
