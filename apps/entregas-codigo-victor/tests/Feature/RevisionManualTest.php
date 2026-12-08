<?php

namespace Tests\Feature;

use App\Models\User;
use App\Services\Runner\CodeRunner;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class RevisionManualTest extends TestCase
{
    use RefreshDatabase;

    public function test_formulario_y_creacion_no_requieren_casos(): void
    {
        $teacher = User::factory()->create(['role' => 'instructor']);
        $this->actingAs($teacher)->get('/instructor/tareas/nueva')->assertOk()
            ->assertDontSee('name="public_tests"', false)
            ->assertDontSee('name="hidden_tests"', false);
        $this->post('/tareas', [
            'title' => 'Suma manual', 'instructions' => 'Suma dos números.',
            'language' => 'python', 'max_attempts' => 2,
            'public_tests' => '', 'hidden_tests' => '',
        ])->assertRedirect();
        $this->assertDatabaseHas('exercises', ['title' => 'Suma manual', 'max_attempts' => 2]);
        $this->assertDatabaseCount('exercise_tests', 0);
    }

    public function test_entrega_sin_casos_no_ejecuta_ni_aprueba_codigo(): void
    {
        $teacher = User::factory()->create(['role' => 'instructor']);
        $student = User::factory()->create(['role' => 'student']);
        $id = DB::table('exercises')->insertGetId([
            'instructor_id' => $teacher->id, 'title' => 'Revisión manual',
            'instructions' => 'Explica y entrega tu solución.', 'language' => 'python',
            'max_attempts' => 2,
        ]);
        $this->mock(CodeRunner::class)->shouldNotReceive('execute');
        $this->actingAs($student)->get('/tareas/'.$id.'?nuevo=1')->assertOk()
            ->assertDontSee('data-run ', false)->assertSee('El instructor revisará');
        $code = 'print(3)';
        $this->postJson(route('module.submit'), [
            'exercise_id' => $id, 'language' => 'python', 'code' => $code,
            'history' => [['kind' => 'typing', 'code' => $code, 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ])->assertCreated()->assertJsonPath('data.run_summary.status', 'pending_review')
            ->assertJsonPath('data.attempts_used', 1);
        $this->assertDatabaseCount('submission_runs', 0);
        $this->assertDatabaseCount('submission_grades', 0);
        $this->assertDatabaseCount('submissions', 1);
        $this->postJson(route('module.submit'), [
            'exercise_id' => $id, 'language' => 'python', 'code' => $code,
            'history' => [['kind' => 'typing', 'code' => $code, 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ])->assertUnprocessable();
    }
}
