<?php

namespace Tests\Unit;

use App\Services\CursosEjercicios;
use PHPUnit\Framework\TestCase;

class CursosEjerciciosTest extends TestCase
{
    private function tarea(int $id, ?string $curso, string $titulo, ?string $fecha, bool $entregada = false): object
    {
        return (object) ['id'=>$id, 'ilia_course_id'=>$curso, 'course_title'=>$titulo,
            'due_at'=>$fecha, 'entregada'=>$entregada, 'submission_count'=>$entregada ? 1 : 0];
    }

    public function test_separa_cursos_con_el_mismo_nombre_y_ordena_por_fecha_con_desempate_estable(): void
    {
        $tasks = collect([
            $this->tarea(1,'curso-a','Gemini paso a paso',null),
            $this->tarea(3,'curso-a','Gemini paso a paso','2030-01-02 12:00:00'),
            $this->tarea(2,'curso-a','Gemini paso a paso','2030-01-02 12:00:00',true),
            $this->tarea(4,'curso-b','Gemini paso a paso','2030-01-01 12:00:00'),
        ]);
        $groups = (new CursosEjercicios)->agrupar($tasks);
        $this->assertCount(2,$groups);
        $a = $groups->firstWhere('key','curso-a');
        $this->assertSame([2,3,1],$a->tasks->pluck('id')->all());
        $this->assertSame([1,2,3],$a->tasks->pluck('task_number')->all());
        $this->assertSame(1,$a->done);
        $this->assertSame(33,$a->percent);
    }

    public function test_un_filtro_no_renumera_las_tareas_y_las_generales_no_desaparecen(): void
    {
        $tasks=collect([$this->tarea(1,null,'','2030-01-01 12:00:00'),
            $this->tarea(2,null,'','2030-01-02 12:00:00')]);
        $group=(new CursosEjercicios)->agrupar($tasks->where('id',2),$tasks)->first();
        $this->assertSame('sin-curso',$group->key);
        $this->assertSame('Ejercicios generales',$group->title);
        $this->assertSame(2,$group->tasks->first()->task_number);
    }
}
