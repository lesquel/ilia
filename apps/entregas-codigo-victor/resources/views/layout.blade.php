<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <title>@yield('title') · ILIA</title>
    <link rel="stylesheet" href="{{ asset('practica/module.css') }}">
    <link rel="stylesheet" href="{{ asset('practica/courses.css') }}">
</head>
<body>
    <header class="topbar">
        <div class="container masthead">
            <a class="brand" href="{{ route('module.dashboard') }}">
                <img class="brand-mark" src="{{ asset('practica/ilia-monogram.png') }}" alt="ILIA">
                <span>ILIA · Código</span>
            </a>
            <form action="{{ route('module.logout') }}" method="POST">
                @csrf
                <button class="secondary" type="submit">Cerrar sesión</button>
            </form>
        </div>
    </header>
    <main class="container">
        <div class="module-context"><p>
            @if (auth()->user()?->ilia_user_id)
                {{ auth()->user()->name }} · sesión ILIA
            @else
                Acceso de práctica local
            @endif
        </p><a href="{{ rtrim(config('practica.ilia_origin'), '/') }}">Volver a ILIA</a></div>
        @yield('content')
    </main>
</body>
</html>
