<?php

use App\Http\Controllers\CodePracticeController as Practice;
use App\Http\Controllers\CodeSandboxController as Sandbox;
use App\Http\Controllers\AccesoIliaController;
use App\Http\Controllers\NormalizacionEntregaController;
use App\Http\Controllers\ReporteEntregasController;
use Illuminate\Support\Facades\Route;

Route::redirect('/', '/modulo');
Route::post('/acceso/ilia', [AccesoIliaController::class, 'entrar'])->middleware('throttle:10,1');
Route::get('/acceso/practica', [Practice::class, 'practiceForm']);
Route::post('/acceso/practica', [Practice::class, 'practiceLogin'])->middleware('throttle:10,1');
Route::get('/acceso/csrf', [Practice::class, 'csrf'])->middleware('throttle:60,1');
Route::post('/acceso/login', [Practice::class, 'login'])->middleware('throttle:10,1');

Route::middleware('auth')->group(function () {
    Route::post('/acceso/salir', [Practice::class, 'logout'])->name('module.logout');
    Route::get('/modulo', [Practice::class, 'dashboard'])->name('module.dashboard');
    Route::get('/modulo/cursos/{course}', [Practice::class, 'course'])
        ->where('course', '[a-zA-Z0-9-]+')->name('module.course');
    Route::get('/instructor/tareas/nueva', [Practice::class, 'newExercise'])->name('module.task.create');
    Route::get('/tareas/{id}', [Practice::class, 'exercise'])->whereNumber('id')->name('module.exercise');
    Route::post('/tareas', [Practice::class, 'createExercise'])->name('module.exercises');
    Route::get('/tareas/{id}/intentos/{submissionId}', [Practice::class, 'studentAttempt'])
        ->whereNumber('id')->whereNumber('submissionId')->name('module.student.attempt');
    Route::post('/instructor/tareas/{id}/intentos', [Practice::class, 'updateAttemptLimit'])
        ->whereNumber('id')->name('module.attempts.limit');
    Route::get('/instructor/tareas/{id}', [Practice::class, 'instructorExercise'])
        ->whereNumber('id')->name('module.instructor.exercise');
    Route::get('/entregas/{id}', [Practice::class, 'review'])->whereNumber('id')->name('module.review');
    Route::post('/api/practica/entregas-codigo', [Practice::class, 'store'])->name('module.submit');
    Route::post('/api/practica/tareas/{id}/ejecutar', [Sandbox::class, 'run'])->whereNumber('id')->middleware('throttle:20,1');
    Route::post('/api/practica/tareas/{id}/archivo', [Sandbox::class, 'upload'])->whereNumber('id')->middleware('throttle:20,1');
    Route::post('/api/practica/entregas/{id}/explicacion', [Sandbox::class, 'explain'])->whereNumber('id');
    Route::post('/api/practica/entregas/{id}/etiqueta', [Sandbox::class, 'label'])->whereNumber('id');
    Route::post('/api/practica/entregas/{id}/asistente', [Sandbox::class, 'assist'])->whereNumber('id');
    Route::post('/api/practica/entregas/{id}/nota-ia', [Sandbox::class, 'override'])->whereNumber('id');
    Route::post('/api/practica/entregas/{id}/nota', [Sandbox::class, 'grade'])->whereNumber('id');
    Route::get('/api/practica/ia/metricas', [Sandbox::class, 'metrics']);
});

// Práctica individual 2.3: traducción de dos orígenes al contrato de entregas.
Route::middleware('auth')->group(function () {
    Route::post('/api/practica/normalizacion-entregas/web',
        [NormalizacionEntregaController::class, 'web']);
    Route::post('/api/practica/normalizacion-entregas/externo',
        [NormalizacionEntregaController::class, 'externo']);
});

// Práctica individual 3.1: reportes con productor, RabbitMQ y consumidor.
Route::middleware('auth')->group(function () {
    Route::post('/api/practica/reportes-entregas', [ReporteEntregasController::class, 'store'])
        ->middleware('throttle:20,1')->name('module.reports.store');
    Route::post('/api/practica/reportes-entregas/sincrono', [ReporteEntregasController::class, 'sincrono'])
        ->middleware('throttle:20,1')->name('module.reports.sync');
    Route::get('/api/practica/tareas/{id}/reportes', [ReporteEntregasController::class, 'index'])
        ->whereNumber('id')->name('module.reports.index');
    Route::get('/api/practica/reportes-entregas/{id}', [ReporteEntregasController::class, 'show'])
        ->whereUuid('id')->name('module.reports.show');
    Route::get('/reportes-entregas/{id}/descargar', [ReporteEntregasController::class, 'descargar'])
        ->whereUuid('id')->name('module.reports.download');
});

// Práctica 3.2: cursos, agenda y enrutamiento de eventos.
Route::middleware('auth')->group(function () {
    Route::get('/api/practica/cursos', [\App\Http\Controllers\AgendaController::class, 'cursos'])->name('module.agenda.courses');
    Route::post('/tareas/{id}/fecha', [\App\Http\Controllers\AgendaController::class, 'fecha'])->whereNumber('id')->name('module.agenda.date');
    Route::post('/api/practica/agenda/eventos', [\App\Http\Controllers\AgendaController::class, 'evento'])->middleware('throttle:30,1');
    Route::get('/api/practica/agenda/eventos/{id}', [\App\Http\Controllers\AgendaController::class, 'show'])->whereUuid('id');
});
