<?php

namespace App\Services\AiRisk;

use Illuminate\Support\Facades\File;

/**
 * Compara una entrega contra un corpus local de ejemplos IA / aula.
 * Mezcla forma del código (tokens estructurales) con léxico/estilo
 * (nombres, docstrings, frases típicas de chat).
 */
final class ReferenceCorpusMatcher
{
    public function __construct(
        private readonly StructuralSimilarity $similarity = new StructuralSimilarity,
        private readonly ?string $corpusPath = null,
    ) {}

    public function match(string $code, string $language): array
    {
        $entries = $this->entriesFor($language);
        if ($entries === []) {
            return [
                'ai_similarity' => 0.0,
                'human_similarity' => 0.0,
                'best_ai_id' => null,
                'best_human_id' => null,
                'corpus_size' => 0,
            ];
        }

        $bestAi = 0.0;
        $bestHuman = 0.0;
        $bestAiId = null;
        $bestHumanId = null;

        foreach ($entries as $entry) {
            $score = $this->combinedScore($code, (string) $entry['code']);
            if (($entry['label'] ?? '') === 'ai') {
                if ($score >= $bestAi) {
                    $bestAi = $score;
                    $bestAiId = $entry['id'] ?? null;
                }
            } elseif (($entry['label'] ?? '') === 'human') {
                if ($score >= $bestHuman) {
                    $bestHuman = $score;
                    $bestHumanId = $entry['id'] ?? null;
                }
            }
        }

        return [
            'ai_similarity' => round($bestAi, 4),
            'human_similarity' => round($bestHuman, 4),
            'best_ai_id' => $bestAiId,
            'best_human_id' => $bestHumanId,
            'corpus_size' => count($entries),
        ];
    }

    /** @return list<array<string, mixed>> */
    public function entriesFor(string $language): array
    {
        $all = $this->load();
        $language = strtolower($language);

        return array_values(array_filter(
            $all,
            fn (array $entry) => strtolower((string) ($entry['language'] ?? '')) === $language
                && is_string($entry['code'] ?? null)
                && $entry['code'] !== '',
        ));
    }

    private function combinedScore(string $left, string $right): float
    {
        if (trim($left) === trim($right)) {
            return 1.0;
        }
        $structural = $this->similarity->score($left, $right);
        $lexical = $this->lexicalScore($left, $right);
        $fingerprint = $this->fingerprintBoost($left, $right);

        return min(1.0, (0.35 * $structural) + (0.55 * $lexical) + (0.10 * $fingerprint));
    }

    private function lexicalScore(string $left, string $right): float
    {
        $a = array_values(array_unique($this->words($left)));
        $b = array_values(array_unique($this->words($right)));
        if ($a === [] || $b === []) {
            return 0.0;
        }
        $intersection = count(array_intersect($a, $b));
        $union = count(array_unique([...$a, ...$b]));

        return $union === 0 ? 0.0 : $intersection / $union;
    }

    /** Empuja el score si ambos comparten huellas típicas de generador. */
    private function fingerprintBoost(string $left, string $right): float
    {
        $marks = [
            'this function', 'this method', 'args:', 'returns:',
            'calculate_total_sum', 'calculatetotalsum', 'process_data',
            'result_value', 'sure!', 'clean implementation', 'let me know',
            '@param', '@return', 'from typing import',
        ];
        $hits = 0;
        $leftL = strtolower($left);
        $rightL = strtolower($right);
        foreach ($marks as $mark) {
            if (str_contains($leftL, $mark) && str_contains($rightL, $mark)) {
                $hits++;
            }
        }

        return min(1.0, $hits / 3);
    }

    /** @return list<string> */
    private function words(string $code): array
    {
        $code = strtolower($code);
        preg_match_all('/[a-z_][a-z0-9_]{1,}/', $code, $matches);
        $stop = ['def', 'return', 'for', 'in', 'if', 'else', 'elif', 'while', 'true', 'false', 'none', 'function', 'const', 'let', 'var', 'php', 'array', 'foreach', 'as'];

        return array_values(array_filter(
            $matches[0] ?? [],
            fn (string $word) => ! in_array($word, $stop, true) && strlen($word) > 1,
        ));
    }

    /** @return list<array<string, mixed>> */
    private function load(): array
    {
        $path = $this->corpusPath ?? (string) config('ai_risk.corpus_path');
        if ($path === '' || ! is_file($path)) {
            return [];
        }

        try {
            $payload = json_decode(File::get($path), true, 512, JSON_THROW_ON_ERROR);
        } catch (\Throwable) {
            return [];
        }

        $entries = $payload['entries'] ?? [];

        return is_array($entries) ? array_values(array_filter($entries, 'is_array')) : [];
    }
}
