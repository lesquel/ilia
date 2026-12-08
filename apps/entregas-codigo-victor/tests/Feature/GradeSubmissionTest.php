<?php

namespace Tests\Feature;

use App\Models\User;
use Database\Seeders\DatabaseSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class GradeSubmissionTest extends TestCase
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

    public function test_instructor_can_grade_submission_with_score_2_to_5(): void
    {
        $instructor = User::where('role', 'instructor')->firstOrFail();
        $student = User::where('role', 'student')->firstOrFail();
        $exerciseId = (int) DB::table('exercises')->where('instructor_id', $instructor->id)->value('id');

        $submissionId = DB::table('submissions')->insertGetId([
            'exercise_id' => $exerciseId,
            'student_id' => $student->id,
            'code' => "def suma(a, b):\n    return a + b\n",
            'history' => json_encode([['kind' => 'typing', 'code' => 'print(1)', 'pasted_chars' => 0]]),
            'ai_usage' => 'none',
            'submitted_at' => now(),
        ]);

        $this->actingAs($instructor)
            ->postJson("/api/practica/entregas/{$submissionId}/nota", [
                'score' => 4,
                'decision' => 'approved',
                'note' => 'Bien planteado.',
            ])
            ->assertCreated()
            ->assertJsonPath('data.score', 4)
            ->assertJsonPath('data.decision', 'approved');

        $this->assertDatabaseHas('submission_grades', [
            'submission_id' => $submissionId,
            'score' => 4,
            'decision' => 'approved',
            'grader_id' => $instructor->id,
        ]);

        $this->actingAs($instructor)
            ->get(route('module.review', $submissionId))
            ->assertOk()
            ->assertSee('Calificar entrega')
            ->assertSee('4 / 5');

        $this->actingAs($student)
            ->get(route('module.exercise', $exerciseId))
            ->assertOk()
            ->assertSee('Feedback del instructor')
            ->assertSee('4 / 5')
            ->assertSee('Bien planteado.');
    }

    public function test_grade_rejects_score_outside_2_to_5(): void
    {
        $instructor = User::where('role', 'instructor')->firstOrFail();
        $student = User::where('role', 'student')->firstOrFail();
        $exerciseId = (int) DB::table('exercises')->where('instructor_id', $instructor->id)->value('id');
        $submissionId = DB::table('submissions')->insertGetId([
            'exercise_id' => $exerciseId,
            'student_id' => $student->id,
            'code' => 'print(1)',
            'history' => json_encode([['kind' => 'typing', 'code' => 'print(1)', 'pasted_chars' => 0]]),
            'ai_usage' => 'none',
            'submitted_at' => now(),
        ]);

        $this->actingAs($instructor)
            ->postJson("/api/practica/entregas/{$submissionId}/nota", [
                'score' => 1,
                'decision' => 'approved',
            ])
            ->assertUnprocessable();
    }

    public function test_revise_notifies_student_and_allows_resubmit_up_to_three(): void
    {
        $instructor = User::where('role', 'instructor')->firstOrFail();
        $student = User::where('role', 'student')->firstOrFail();
        $exerciseId = (int) DB::table('exercises')->where('instructor_id', $instructor->id)->value('id');
        $language = (string) DB::table('exercises')->where('id', $exerciseId)->value('language');

        $firstId = DB::table('submissions')->insertGetId([
            'exercise_id' => $exerciseId,
            'student_id' => $student->id,
            'code' => "print('v1')",
            'history' => json_encode([['kind' => 'typing', 'code' => "print('v1')", 'pasted_chars' => 0]]),
            'ai_usage' => 'none',
            'submitted_at' => now(),
        ]);

        $this->actingAs($instructor)
            ->postJson("/api/practica/entregas/{$firstId}/nota", [
                'score' => 2,
                'decision' => 'revise',
                'note' => 'Falta el caso borde.',
            ])
            ->assertCreated()
            ->assertJsonPath('data.decision', 'revise')
            ->assertJsonPath('data.student_notified', true)
            ->assertJsonPath('data.attempts_left', 2);

        $this->assertDatabaseHas('practice_notifications', [
            'user_id' => $student->id,
            'exercise_id' => $exerciseId,
            'submission_id' => $firstId,
            'kind' => 'grade_revise',
        ]);

        $this->actingAs($student)
            ->get(route('module.dashboard'))
            ->assertOk()
            ->assertSee('Debes corregir')
            ->assertSee('Corregir ahora')
            ->assertSee('A corregir: 1');

        $this->actingAs($student)
            ->get(route('module.exercise', ['id'=>$exerciseId,'nuevo'=>1]))
            ->assertOk()
            ->assertSee('Debes corregir')
            ->assertSee('Volver a entregar')
            ->assertSee("print('v1')")
            ->assertSee('Falta el caso borde.');

        $payload = [
            'exercise_id' => $exerciseId,
            'language' => $language,
            'code' => "print('v2')",
            'history' => [['kind' => 'typing', 'code' => "print('v2')", 'pasted_chars' => 0]],
            'ai_usage' => 'none',
        ];

        $this->actingAs($student)
            ->postJson(route('module.submit'), $payload)
            ->assertCreated()
            ->assertJsonPath('data.attempts_used', 2)
            ->assertJsonPath('data.attempts_left', 1);

        // Segunda entrega en revisión: no permite otra hasta nota.
        $this->actingAs($student)
            ->postJson(route('module.submit'), [
                ...$payload,
                'code' => "print('too-soon')",
                'history' => [['kind' => 'typing', 'code' => "print('too-soon')", 'pasted_chars' => 0]],
            ])
            ->assertUnprocessable()
            ->assertJsonValidationErrors(['code']);

        $secondId = (int) DB::table('submissions')
            ->where('exercise_id', $exerciseId)
            ->where('student_id', $student->id)
            ->orderByDesc('id')
            ->value('id');

        $this->actingAs($instructor)
            ->postJson("/api/practica/entregas/{$secondId}/nota", [
                'score' => 3,
                'decision' => 'revise',
            ])
            ->assertCreated()
            ->assertJsonPath('data.attempts_left', 1);

        $this->actingAs($student)
            ->postJson(route('module.submit'), [
                ...$payload,
                'code' => "print('v3')",
                'history' => [['kind' => 'typing', 'code' => "print('v3')", 'pasted_chars' => 0]],
            ])
            ->assertCreated()
            ->assertJsonPath('data.attempts_used', 3)
            ->assertJsonPath('data.attempts_left', 0);

        $thirdId = (int) DB::table('submissions')
            ->where('exercise_id', $exerciseId)
            ->where('student_id', $student->id)
            ->orderByDesc('id')
            ->value('id');

        $this->actingAs($instructor)
            ->postJson("/api/practica/entregas/{$thirdId}/nota", [
                'score' => 2,
                'decision' => 'revise',
            ])
            ->assertCreated()
            ->assertJsonPath('data.attempts_left', 0);

        $this->actingAs($student)
            ->postJson(route('module.submit'), [
                ...$payload,
                'code' => "print('v4')",
                'history' => [['kind' => 'typing', 'code' => "print('v4')", 'pasted_chars' => 0]],
            ])
            ->assertUnprocessable()
            ->assertJsonValidationErrors(['code']);

        $this->actingAs($student)
            ->get(route('module.exercise', $exerciseId))
            ->assertOk()
            ->assertSee('Sin intentos');
    }
}
