@if(method_exists($pages,'hasPages') && $pages->hasPages())
<nav class="attempt-pagination" aria-label="Paginación">
@if($pages->previousPageUrl())<a class="secondary" href="{{ $pages->previousPageUrl() }}">Anterior</a>@endif
<span class="hint">Página {{ $pages->currentPage() }} de {{ $pages->lastPage() }}</span>
@if($pages->nextPageUrl())<a class="secondary" href="{{ $pages->nextPageUrl() }}">Siguiente</a>@endif
</nav>
@endif
