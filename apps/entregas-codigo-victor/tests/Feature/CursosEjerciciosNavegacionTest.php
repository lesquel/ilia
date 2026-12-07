<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class CursosEjerciciosNavegacionTest extends TestCase
{
    use RefreshDatabase;

    public function test_un_instructor_no_abre_el_curso_de_otro_por_url(): void
    {
        $owner=User::factory()->create(['role'=>'instructor']);
        $other=User::factory()->create(['role'=>'instructor']);
        DB::table('exercises')->insert(['instructor_id'=>$owner->id,'title'=>'Privada',
            'instructions'=>'Ejercicio del propietario','language'=>'python',
            'ilia_course_id'=>'11111111-1111-4111-8111-111111111111','course_title'=>'Curso privado']);
        $this->actingAs($other)->get('/modulo/cursos/11111111-1111-4111-8111-111111111111')->assertNotFound();
        $this->actingAs($owner)->get('/modulo/cursos/11111111-1111-4111-8111-111111111111')
            ->assertOk()->assertSee('Privada')->assertSee('Tarea 1');
    }

    public function test_solo_el_instructor_abre_el_formulario_y_no_hay_scroll_de_dialogo(): void
    {
        $student=User::factory()->create(['role'=>'student']);
        $teacher=User::factory()->create(['role'=>'instructor']);
        $this->actingAs($student)->get('/instructor/tareas/nueva')->assertForbidden();
        $this->actingAs($teacher)->get('/instructor/tareas/nueva')->assertOk()
            ->assertSee('name="instructions"',false)->assertDontSee('<dialog',false);
    }
    public function test_instructor_ve_y_abre_su_curso_sin_tareas_pero_no_un_curso_ajeno(): void
    {
        $teacher=User::factory()->create(['role'=>'instructor',
            'ilia_user_id'=>'22222222-2222-4222-8222-222222222222']);
        $course='33333333-3333-4333-8333-333333333333';
        $this->withoutMiddleware(\App\Http\Middleware\ValidarIdentidadIlia::class);
        $this->mock(\App\Services\CursosIlia::class, function ($mock) use ($course) {
            $mock->shouldReceive('listar')->andReturn([
                ['id'=>$course,'title'=>'Mi curso sin tareas','slug'=>'mi-curso'],
            ]);
        });
        $this->actingAs($teacher)->get('/modulo')->assertOk()
            ->assertSee('Mi curso sin tareas')->assertSee('0 ejercicios de código');
        $this->get('/modulo/cursos/'.$course)->assertOk()
            ->assertSee('Este curso todavía no tiene tareas')
            ->assertSee(route('module.task.create', ['curso'=>$course]));
        $this->get('/modulo/cursos/44444444-4444-4444-8444-444444444444')->assertNotFound();
    }
}
