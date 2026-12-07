<?php

namespace App\Services;

use Illuminate\Support\Collection;
use Illuminate\Support\Str;

/** Proyeccion visual: no cambia ejercicios, entregas ni eventos persistidos. */
class CursosEjercicios
{
    public function clave(object $tarea): string
    {
        if (! empty($tarea->ilia_course_id)) return $tarea->ilia_course_id;
        return empty($tarea->course_title) ? 'sin-curso' : 'local-'.substr(hash('sha256', $tarea->course_title), 0, 16);
    }

    public function agrupar(Collection $tareas, ?Collection $referencia = null): Collection
    {
        $numeros = [];
        foreach (($referencia ?? $tareas)->groupBy(fn ($t) => $this->clave($t)) as $grupo) {
            foreach ($this->ordenar($grupo)->values() as $indice => $tarea) $numeros[$tarea->id] = $indice + 1;
        }
        return $tareas->groupBy(fn ($t) => $this->clave($t))->map(function ($grupo, $clave) use ($numeros) {
            $ordenadas = $this->ordenar($grupo)->values();
            foreach ($ordenadas as $tarea) $tarea->task_number = $numeros[$tarea->id];
            $titulo = $ordenadas->first()->course_title ?: 'Ejercicios generales';
            $completadas = $ordenadas->filter(fn ($t) => (bool) ($t->entregada ?? false))->count();
            return (object) [
                'key' => $clave, 'title' => $titulo,
                'initial' => mb_strtoupper(mb_substr($titulo, 0, 1)),
                'tone' => $this->tono($titulo), 'tasks' => $ordenadas,
                'total' => $ordenadas->count(), 'done' => $completadas,
                'percent' => (int) round(100 * $completadas / $ordenadas->count()),
                'submissions' => $ordenadas->sum('submission_count'),
            ];
        })->values();
    }

    public function incluirCursos(Collection $grupos, array $catalogo): Collection
    {
        $porId = $grupos->keyBy('key');
        foreach ($catalogo as $curso) {
            if ($porId->has($curso['id'])) continue;
            $titulo = $curso['title'];
            $porId->put($curso['id'], (object) [
                'key' => $curso['id'], 'title' => $titulo,
                'initial' => mb_strtoupper(mb_substr($titulo, 0, 1)),
                'tone' => $this->tono($titulo), 'tasks' => collect(),
                'total' => 0, 'done' => 0, 'percent' => 0, 'submissions' => 0,
            ]);
        }
        return $porId->values();
    }

    private function ordenar(Collection $tareas): Collection
    {
        return $tareas->sort(fn ($a, $b) =>
            strcmp($a->timeline_due_at ?? $a->due_at ?? '9999', $b->timeline_due_at ?? $b->due_at ?? '9999')
            ?: $a->id <=> $b->id);
    }

    private function tono(string $titulo): string
    {
        $slug = Str::slug($titulo);
        if (str_contains($slug, 'gemini')) return 'violet';
        if (str_contains($slug, 'evaluacion')) return 'rose';
        if (str_contains($slug, 'notebook')) return str_contains($slug, 'aula') ? 'green' : 'teal';
        if (str_contains($slug, 'prompt')) return 'gold';
        if (str_contains($slug, 'forms')) return 'plum';
        if (str_contains($slug, 'canva')) return 'cyan';
        if ($slug === 'ia-para-docentes') return 'rust';
        return 'blue';
    }
}
