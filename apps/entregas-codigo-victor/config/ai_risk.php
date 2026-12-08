<?php

return [
    'version' => '2',
    'weights' => [
        'declaration_vs_paste' => 40,
        'paste_without_edits' => 35,
        'watermark_canary_hit' => 45,
        'watermark_vs_declaration' => 30,
        'all_tests_after_single_paste' => 25,
        'style_llm' => 15,
        'corpus_ai_match' => 22,
        'watermark_tool_artifact' => 18,
        'structural_clone' => 20,
        'watermark_stripped_suspect' => 18,
        'fast_submit' => 12,
        'style_shift' => 12,
        'watermark_external' => 15,
        'enunciado_copied' => 16,
    ],
    'paste_strong_chars' => 800,
    // Fracción del enunciado que debe estar seleccionada al copiar para marcar la señal.
    'enunciado_copy_coverage' => 0.7,
    // Parecido mínimo al corpus IA, y margen sobre el mejor ejemplo humano.
    'corpus_ai_threshold' => 0.72,
    'corpus_ai_margin' => 0.08,
    'corpus_path' => resource_path('ai_risk/corpus.json'),
    'external_url' => env('WATERMARK_EXTERNAL_URL', ''),
    'external_key' => env('WATERMARK_EXTERNAL_KEY', ''),
];
