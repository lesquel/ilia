@extends('layout')
@section('title','Mi intento '.$attemptNumber)
@section('content')
<a class="back-link" href="{{ route('module.exercise',$exercise->id) }}">@include('partials.icon',['name'=>'back']) Volver a mis intentos</a>
<header class="workspace-heading"><div><p class="eyebrow">{{ $exercise->title }}</p><h1>Intento {{ $attemptNumber }}</h1><p>{{ \Carbon\CarbonImmutable::parse($submission->submitted_at,'UTC')->setTimezone(config('agenda.timezone'))->format('d/m/Y H:i') }} · {{ $grade ? ($grade->decision==='approved' ? 'Aprobado' : 'Requiere corrección') : 'En revisión' }}</p></div></header>
@if($grade)<section class="card"><h2>Revisión del instructor</h2><p class="grade-value">{{ $grade->score }} / 5</p>@if($grade->note)<p class="preserve">{{ $grade->note }}</p>@endif</section>@endif
<section class="card"><h2>Código entregado</h2><pre class="attempt-code" tabindex="0">{{ $submission->code }}</pre><p class="hint">Esta es la solución guardada en este intento. Abrirla no modifica la entrega.</p></section>
<section class="card"><div class="section-heading"><h2>Historial de este intento</h2><div class="row controls"><button type="button" class="secondary" id="previous">← Anterior</button><span id="position" aria-live="polite"></span><button type="button" class="secondary" id="next">Siguiente →</button></div></div><p id="change-type"></p><div class="compare"><div><h3>Versión anterior</h3><pre id="before-code" tabindex="0"></pre></div><div><h3>Versión de este paso</h3><pre id="current-code" tabindex="0"></pre></div></div></section>
<script id="history" type="application/json">{!! json_encode($history, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_THROW_ON_ERROR) !!}</script>
<script src="{{ asset('practica/review.js') }}" defer></script>
@endsection
