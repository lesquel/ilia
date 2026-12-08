<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('exercises', function (Blueprint $table) {
            $table->text('starter_code')->nullable();
            $table->unsignedInteger('time_limit_ms')->default(3000);
            $table->unsignedSmallInteger('memory_mb')->default(64);
            $table->string('ai_policy', 20)->default('declare_ok');
        });

        Schema::create('exercise_tests', function (Blueprint $table) {
            $table->id();
            $table->foreignId('exercise_id')->constrained()->cascadeOnDelete();
            $table->string('name', 120);
            $table->string('visibility', 10);
            $table->text('stdin')->nullable();
            $table->text('expected_stdout');
            $table->unsignedSmallInteger('weight')->default(1);
            $table->unsignedSmallInteger('sort')->default(0);
        });

        Schema::create('exercise_watermarks', function (Blueprint $table) {
            $table->id();
            $table->foreignId('exercise_id')->constrained()->cascadeOnDelete();
            $table->string('kind', 40);
            $table->text('payload');
            $table->boolean('active')->default(true);
        });

        Schema::create('exercise_views', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->foreignId('exercise_id')->constrained()->cascadeOnDelete();
            $table->timestamp('opened_at');
            $table->unique(['user_id', 'exercise_id']);
        });

        Schema::create('submission_runs', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->foreignId('exercise_id')->constrained()->cascadeOnDelete();
            $table->string('status', 20);
            $table->text('stdout')->nullable();
            $table->text('stderr')->nullable();
            $table->unsignedSmallInteger('passed')->default(0);
            $table->unsignedSmallInteger('failed')->default(0);
            $table->json('failed_test_ids');
            $table->boolean('timed_out')->default(false);
            $table->unsignedInteger('duration_ms')->default(0);
            $table->timestamp('created_at')->useCurrent();
        });

        Schema::create('submission_ai_assessments', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->constrained()->cascadeOnDelete();
            $table->unsignedTinyInteger('score');
            $table->string('band', 10);
            $table->json('signals');
            $table->string('version', 20);
            $table->timestamp('created_at')->useCurrent();
        });

        Schema::create('submission_ai_labels', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->constrained()->cascadeOnDelete();
            $table->boolean('agrees');
            $table->string('note', 500)->nullable();
            $table->foreignId('actor_id')->constrained('users');
            $table->timestamp('created_at')->useCurrent();
        });

        Schema::create('submission_explanations', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->constrained()->cascadeOnDelete();
            $table->text('body');
            $table->timestamp('created_at')->useCurrent();
        });

        Schema::create('submission_ai_overrides', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->constrained()->cascadeOnDelete();
            $table->string('band', 10);
            $table->string('note', 500);
            $table->foreignId('actor_id')->constrained('users');
            $table->timestamp('created_at')->useCurrent();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('submission_ai_overrides');
        Schema::dropIfExists('submission_explanations');
        Schema::dropIfExists('submission_ai_labels');
        Schema::dropIfExists('submission_ai_assessments');
        Schema::dropIfExists('submission_runs');
        Schema::dropIfExists('exercise_views');
        Schema::dropIfExists('exercise_watermarks');
        Schema::dropIfExists('exercise_tests');
        Schema::table('exercises', function (Blueprint $table) {
            $table->dropColumn(['starter_code', 'time_limit_ms', 'memory_mb', 'ai_policy']);
        });
    }
};
