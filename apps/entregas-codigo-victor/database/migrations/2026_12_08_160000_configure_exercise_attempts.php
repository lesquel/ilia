<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('exercises', function (Blueprint $table) {
            $table->unsignedTinyInteger('max_attempts')->default(3);
        });
        Schema::table('submissions', function (Blueprint $table) {
            $table->unsignedInteger('attempt_number')->nullable();
        });
        // Conserva todas las entregas antiguas, incluso si exceden el limite nuevo.
        $counts = [];
        DB::table('submissions')->select('id', 'exercise_id', 'student_id')->orderBy('id')
            ->chunkById(500, function ($rows) use (&$counts) {
                foreach ($rows as $row) {
                    $key = $row->exercise_id.':'.$row->student_id;
                    $counts[$key] = ($counts[$key] ?? 0) + 1;
                    DB::table('submissions')->where('id', $row->id)->update(['attempt_number' => $counts[$key]]);
                }
            });
        Schema::table('submissions', function (Blueprint $table) {
            $table->unique(['exercise_id', 'student_id', 'attempt_number'], 'submission_exercise_student_attempt_unique');
        });
    }

    public function down(): void
    {
        Schema::table('submissions', function (Blueprint $table) {
            $table->dropUnique('submission_exercise_student_attempt_unique');
            $table->dropColumn('attempt_number');
        });
        Schema::table('exercises', fn (Blueprint $table) => $table->dropColumn('max_attempts'));
    }
};
