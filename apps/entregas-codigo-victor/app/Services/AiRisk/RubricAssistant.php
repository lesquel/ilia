<?php

namespace App\Services\AiRisk;

/** Preguntas de revisión a partir de las señales. No cambia la nota. */
final class RubricAssistant
{
    public function suggest(array $assessment, bool $testsPassed): array
    {
        $questions = [];
        $codes = array_column($assessment['signals'] ?? [], 'code');
        if (in_array('declaration_vs_paste', $codes, true) || in_array('watermark_vs_declaration', $codes, true)) {
            $questions[] = 'La declaración no coincide con el historial. ¿Puedes contar, con tus palabras, qué parte escribiste tú?';
        }
        if (in_array('paste_without_edits', $codes, true)) {
            $questions[] = 'Hay un pegado grande y casi ninguna edición después. ¿Qué cambiarías si el enunciado pidiera un caso más?';
        }
        if (! $testsPassed) {
            $questions[] = 'Algunos casos no pasan. ¿Cuál es el primer caso que falla y por qué?';
        }
        if ($questions === []) {
            $questions[] = 'Explícale a un compañero qué hace la primera función, sin leer el código en voz alta.';
        }

        return [
            'summary' => 'Revisión asistida por la rúbrica del módulo. La nota la pone el instructor.',
            'suggested_questions' => $questions,
            'confidence' => count($codes) > 0 ? 'media' : 'baja',
        ];
    }
}
