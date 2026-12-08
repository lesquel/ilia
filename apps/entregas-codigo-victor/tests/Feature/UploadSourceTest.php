<?php

namespace Tests\Feature;

use App\Models\User;
use Database\Seeders\DatabaseSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class UploadSourceTest extends TestCase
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

    public function test_student_can_upload_source_and_get_watermark_scan(): void
    {
        $student = User::where('role', 'student')->firstOrFail();
        $exerciseId = (int) DB::table('exercises')->value('id');
        $token = (string) (DB::table('exercise_watermarks')->where('exercise_id', $exerciseId)->value('payload')
            ?: 'ILIA-CANARY-test');

        if (! DB::table('exercise_watermarks')->where('exercise_id', $exerciseId)->exists()) {
            DB::table('exercise_watermarks')->insert([
                'exercise_id' => $exerciseId,
                'kind' => 'canary_token',
                'payload' => $token,
                'active' => true,
            ]);
        }

        $file = UploadedFile::fake()->createWithContent(
            'solucion.py',
            "print(1)\n# {$token}\n",
        );

        $this->actingAs($student)
            ->post("/api/practica/tareas/{$exerciseId}/archivo", ['file' => $file])
            ->assertOk()
            ->assertJsonPath('data.canary_hit', true)
            ->assertJsonPath('data.filename', 'solucion.py');
    }

    public function test_upload_rejects_wrong_type(): void
    {
        $student = User::where('role', 'student')->firstOrFail();
        $exerciseId = (int) DB::table('exercises')->value('id');

        $this->actingAs($student)
            ->post("/api/practica/tareas/{$exerciseId}/archivo", [
                'file' => UploadedFile::fake()->create('foto.jpg', 20, 'image/jpeg'),
            ])
            ->assertUnprocessable();
    }
}
