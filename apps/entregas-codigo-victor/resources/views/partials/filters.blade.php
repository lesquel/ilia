<form action="{{ route('module.dashboard') }}" method="GET" class="course-filters" aria-label="Filtrar ejercicios">
<label class="search-box"><span class="sr-only">Buscar tarea o curso</span>@include('partials.icon',['name'=>'search'])<input name="q" type="search" maxlength="120" value="{{ request('q') }}" placeholder="Buscar curso o ejercicio"></label>
<div class="filter-icons" role="group" aria-label="Estado de las tareas">
@foreach(['todos'=>['grid','Todas las tareas'],'atrasados'=>['clock','Atrasadas'],'proximos'=>['calendar','Próximos siete días'],'entregadas'=>['check','Completadas'],'corregir'=>['refresh','A corregir']] as $value=>$filter)
<button type="submit" name="estado" value="{{ $value }}" @class(['icon-button','is-active'=>request('estado','todos')===$value]) title="{{ $filter[1] }}" aria-label="{{ $filter[1] }}" aria-pressed="{{ request('estado','todos')===$value ? 'true' : 'false' }}">@include('partials.icon',['name'=>$filter[0]])</button>
@endforeach
<a class="icon-button" href="{{ route('module.dashboard') }}" title="Restablecer filtros" aria-label="Restablecer filtros">@include('partials.icon',['name'=>'reset'])</a>
<a class="icon-button" href="{{ request()->fullUrl() }}" title="Actualizar ejercicios" aria-label="Actualizar ejercicios">@include('partials.icon',['name'=>'refresh'])</a>
</div><button type="submit" class="sr-only">Buscar</button>
</form>
