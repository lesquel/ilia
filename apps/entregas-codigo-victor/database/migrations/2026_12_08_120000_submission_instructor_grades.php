<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('submission_grades', function (Blueprint $table) {
            $table->id();
            $table->foreignId('submission_id')->constrained('submissions')->cascadeOnDelete();
            $table->unsignedTinyInteger('score'); // 2..5
            $table->string('decision', 20); // approved | revise
            $table->string('note', 500)->nullable();
            $table->foreignId('grader_id')->constrained('users')->cascadeOnDelete();
            $table->timestamp('created_at')->useCurrent();
            $table->unique('submission_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('submission_grades');
    }
};
