<?php

namespace Tests\Feature;

use App\Models\User;
use Database\Seeders\DatabaseSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class SandboxIaTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        config([
            'practica.student_password' => 'student-test-fixture',
            'practica.instructor_password' => 'instructor-test-fixture',
        ]);
        $this->seed(DatabaseSeeder::class);
    }

    public function test_student_sees_public_cases_and_only_a_hidden_count(): void
    {
        $instructor = User::where('role', 'instructor')->firstOrFail();
        $student = User::where('role', 'student')->firstOrFail();
        $id = DB::table('exercises')->insertGetId([
            'instructor_id' => $instructor->id,
            'title' => 'Eco',
            'instructions' => 'Imprime la entrada.',
            'language' => 'php',
            'time_limit_ms' => 3000,
            'memory_mb' => 64,
            'ai_policy' => 'declare_ok',
        ]);
        DB::table('exercise_tests')->insert([
            ['exercise_id' => $id, 'name' => 'público', 'visibility' => 'public', 'stdin' => "hola\n", 'expected_stdout' => 'hola', 'weight' => 1, 'sort' => 0],
            ['exercise_id' => $id, 'name' => 'oculto', 'visibility' => 'hidden', 'stdin' => "clave\n", 'expected_stdout' => 'otra', 'weight' => 1, 'sort' => 1],
        ]);

        $preview = $this->actingAs($student)->postJson("/api/practica/tareas/{$id}/ejecutar", [
            'language' => 'php',
            'code' => "fwrite(STDOUT, trim(fgets(STDIN)));",
        ])->assertOk();
        $preview->assertJsonPath('data.public_results.0.passed', true);
        $preview->assertJsonPath('data.hidden_failed', 0);

        $code = "fwrite(STDOUT, trim(fgets(STDIN)));";
        $submitted = $this->actingAs($student)->postJson('/api/practica/entregas-codigo', [
            'exercise_id' => $id,
            'language' => 'php',
            'code' => $code,
            'history' => [['kind' => 'typing', 'code' => $code, 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ])->assertCreated();
        $submitted->assertJsonPath('data.run_summary.hidden_failed', 1);
        $this->assertStringNotContainsString('otra', $submitted->getContent());
    }

    public function test_wrong_language_is_rejected(): void
    {
        $student = User::where('role', 'student')->firstOrFail();
        $this->actingAs($student)->postJson('/api/practica/tareas/1/ejecutar', [
            'language' => 'javascript',
            'code' => 'console.log(1)',
        ])->assertUnprocessable()->assertJsonPath('error', 'language_mismatch');
    }

    public function test_instructor_can_label_and_request_rubric_questions(): void
    {
        $student = User::where('role', 'student')->firstOrFail();
        $instructor = User::where('role', 'instructor')->firstOrFail();
        $code = "print('ILIA-CANARY-zzzz9999')\n";
        DB::table('exercise_watermarks')->insert([
            'exercise_id' => 1, 'kind' => 'canary_token', 'payload' => 'ILIA-CANARY-zzzz9999', 'active' => true,
        ]);
        $created = $this->actingAs($student)->postJson('/api/practica/entregas-codigo', [
            'exercise_id' => 1,
            'language' => 'python',
            'code' => $code,
            'history' => [['kind' => 'typing', 'code' => $code, 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ])->assertCreated();
        $id = $created->json('data.submission_id');
        $this->assertSame('high', $created->json('data.ai_risk.band'));
        $this->assertStringNotContainsString('ILIA-CANARY', json_encode($created->json('data.ai_risk')));

        $this->actingAs($instructor)->postJson("/api/practica/entregas/{$id}/etiqueta", [
            'agrees' => false, 'note' => 'Lo escribió en clase.',
        ])->assertCreated();
        $this->actingAs($instructor)->postJson("/api/practica/entregas/{$id}/asistente")
            ->assertOk()
            ->assertJsonStructure(['data' => ['suggested_questions', 'summary', 'confidence']]);
        $this->actingAs($instructor)->postJson("/api/practica/entregas/{$id}/nota-ia", [
            'band' => 'low', 'note' => 'Lo revisé en persona.',
        ])->assertCreated();
        $this->actingAs($instructor)->getJson('/api/practica/ia/metricas')->assertOk()->assertJsonStructure(['data' => ['bands', 'runs', 'timeouts']]);
    }

    public function test_ai_style_submission_surfaces_corpus_reason_to_student(): void
    {
        $student = User::where('role', 'student')->firstOrFail();
        $code = <<<'PY'
def calculate_total_sum(numbers):
    """This function calculates the sum of all numbers in the list.

    Args:
        numbers (list): A list of numbers.

    Returns:
        int: The total sum.
    """
    total = 0
    for number in numbers:
        total += number
    return total
PY;
        $created = $this->actingAs($student)->postJson('/api/practica/entregas-codigo', [
            'exercise_id' => 1,
            'language' => 'python',
            'code' => $code,
            'history' => [['kind' => 'typing', 'code' => $code, 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ])->assertCreated();

        $reasons = $created->json('data.ai_risk.reasons') ?? [];
        $this->assertNotSame('low', $created->json('data.ai_risk.band'));
        $this->assertTrue(collect($reasons)->contains(
            fn ($reason) => str_contains((string) $reason, 'corpus') || str_contains((string) $reason, 'generador') || str_contains((string) $reason, 'IA'),
        ));

        $signals = DB::table('submission_ai_assessments')->where('submission_id', $created->json('data.submission_id'))->value('signals');
        $decoded = json_decode((string) $signals, true) ?: [];
        $this->assertContains('corpus_ai_match', array_column($decoded, 'code'));
    }
}
