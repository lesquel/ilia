<?php

namespace App\Services;

use Illuminate\Support\Facades\DB;
use Illuminate\Validation\ValidationException;

class IntentosTarea
{
    public function limite(object $exercise): int
    {
        return max(1, min(5, (int) ($exercise->max_attempts ?? 3)));
    }

    public function estado(object $exercise, int $studentId): array
    {
        $query = DB::table('submissions')->where('exercise_id', $exercise->id)->where('student_id', $studentId);
        $used = (clone $query)->count();
        $latest = (clone $query)->orderByDesc('id')->first();
        $grade = $latest ? DB::table('submission_grades')->where('submission_id', $latest->id)->first() : null;
        $left = max(0, $this->limite($exercise) - $used);
        return [
            'used' => $used, 'left' => $left, 'max' => $this->limite($exercise),
            'latest' => $latest, 'grade' => $grade,
            'awaiting' => $latest !== null && $grade === null,
            'can_submit' => $left > 0 && ($latest === null || $grade?->decision === 'revise'),
        ];
    }

    public function comprobar(object $exercise, int $studentId): array
    {
        $state = $this->estado($exercise, $studentId);
        $message = match (true) {
            $state['left'] === 0 => 'Ya usaste los '.$state['max'].' intentos de esta tarea.',
            $state['grade']?->decision === 'approved' => 'Esta tarea ya fue aprobada. No hace falta volver a entregar.',
            $state['awaiting'] => 'Ya tienes una entrega en revisión. Espera la nota del instructor antes de enviar otra.',
            ! $state['can_submit'] => 'El instructor debe solicitar una corrección antes de otro intento.',
            default => null,
        };
        if ($message) throw ValidationException::withMessages(['code' => $message]);
        return $state;
    }
}
