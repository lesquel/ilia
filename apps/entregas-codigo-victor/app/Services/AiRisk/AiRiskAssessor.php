<?php

namespace App\Services\AiRisk;

/** Funde señales de proceso, estilo, corpus de referencia, tests y marcas. */
final class AiRiskAssessor
{
    public function __construct(
        private readonly WatermarkScanner $watermarks = new WatermarkScanner,
        private readonly ReferenceCorpusMatcher $corpus = new ReferenceCorpusMatcher,
    ) {}

    public function assess(array $input): array
    {
        $weights = config('ai_risk.weights');
        $history = $input['history'] ?? [];
        $usage = $input['ai_usage'] ?? 'none';
        $code = (string) ($input['code'] ?? '');
        $language = (string) ($input['language'] ?? 'python');
        $marks = $input['watermarks'] ?? [];
        $signals = [];

        $largest = 0;
        $pastes = 0;
        $editsAfter = 0;
        $seenPaste = false;
        foreach ($history as $step) {
            $kind = $step['kind'] ?? 'typing';
            if ($kind === 'paste') {
                $pastes++;
                $size = (int) ($step['pasted_chars'] ?? 0);
                if ($size >= $largest) {
                    $largest = $size;
                    $editsAfter = 0;
                    $seenPaste = true;
                }
            } elseif ($seenPaste) {
                $editsAfter++;
            }
        }
        $lastKind = $history === [] ? 'typing' : ($history[array_key_last($history)]['kind'] ?? 'typing');
        $honest = in_array($usage, ['generation', 'consultation'], true);

        if ($usage === 'none' && $largest >= (int) config('ai_risk.paste_strong_chars')) {
            $signals[] = $this->signal('declaration_vs_paste', $weights, ['pasted_chars' => $largest]);
        }
        if ($largest >= (int) config('ai_risk.paste_strong_chars') && $editsAfter === 0 && $lastKind === 'paste') {
            $weight = $honest ? (int) ($weights['paste_without_edits'] / 3) : $weights['paste_without_edits'];
            $signals[] = ['code' => 'paste_without_edits', 'weight' => $weight, 'strength' => $honest ? 'medium' : 'strong', 'evidence' => ['pasted_chars' => $largest]];
        }
        if (! empty($input['tests_all_passed']) && $pastes === 1 && $editsAfter === 0) {
            $signals[] = $this->signal('all_tests_after_single_paste', $weights, ['pastes' => $pastes]);
        }
        if ($this->looksGenerated($code, $language) && ! $honest) {
            $signals[] = $this->signal('style_llm', $weights, ['language' => $language]);
        }

        $corpusMatch = $input['corpus_match'] ?? $this->corpus->match($code, $language);
        $aiSim = (float) ($corpusMatch['ai_similarity'] ?? 0);
        $humanSim = (float) ($corpusMatch['human_similarity'] ?? 0);
        $threshold = (float) config('ai_risk.corpus_ai_threshold', 0.72);
        $margin = (float) config('ai_risk.corpus_ai_margin', 0.08);
        if ($aiSim >= $threshold && ($aiSim - $humanSim) >= $margin && ! $honest) {
            $signals[] = $this->signal('corpus_ai_match', $weights, [
                'ai_similarity' => $aiSim,
                'human_similarity' => $humanSim,
                'best_ai_id' => $corpusMatch['best_ai_id'] ?? null,
                'corpus_size' => $corpusMatch['corpus_size'] ?? 0,
            ]);
        }

        if (! empty($input['enunciado_copied'])) {
            $signals[] = $this->signal('enunciado_copied', $weights, [
                'coverage' => $input['enunciado_copy_coverage'] ?? null,
            ]);
        }
        if (($input['peer_similarity'] ?? 0) >= 0.85) {
            $signals[] = $this->signal('structural_clone', $weights, ['similarity' => $input['peer_similarity']]);
        }
        if (isset($input['prior_paste_ratio'], $input['paste_ratio']) && $input['paste_ratio'] - $input['prior_paste_ratio'] >= 0.6) {
            $signals[] = $this->signal('style_shift', $weights, []);
        }
        $opened = $input['opened_at'] ?? null;
        $submitted = $input['submitted_at'] ?? null;
        if ($opened && $submitted && $submitted->diffInSeconds($opened) < 15 && $largest > 200) {
            $signals[] = $this->signal('fast_submit', $weights, ['seconds' => $submitted->diffInSeconds($opened)]);
        }

        foreach ($this->watermarks->scan($code, $language, $history, $marks) as $hit) {
            $codeName = $hit['code'];
            $strength = $codeName === 'watermark_canary_hit' ? 'strong' : 'medium';
            $signals[] = [
                'code' => $codeName,
                'weight' => $weights[$codeName] ?? 10,
                'strength' => $strength,
                'evidence' => $hit['evidence'],
            ];
            if ($codeName === 'watermark_canary_hit' && $usage === 'none') {
                $signals[] = $this->signal('watermark_vs_declaration', $weights, ['declared' => 'none']);
            }
        }
        if ($this->watermarks->strippedSuspect($code, $history, $marks)) {
            $signals[] = $this->signal('watermark_stripped_suspect', $weights, []);
        }

        $score = min(100, array_sum(array_column($signals, 'weight')));
        $strong = count(array_filter($signals, fn ($signal) => $signal['strength'] === 'strong'));
        $contradiction = collect($signals)->contains(fn ($signal) => in_array($signal['code'], ['declaration_vs_paste', 'watermark_vs_declaration'], true));
        $band = ($strong >= 2 || ($strong >= 1 && $contradiction)) ? 'high' : ($score >= 25 ? 'medium' : 'low');
        if ($honest && $band === 'high' && $strong < 2) {
            $band = 'medium';
        }

        return [
            'score' => $score,
            'band' => $band,
            'signals' => $signals,
            'version' => (string) config('ai_risk.version'),
            'corpus' => $corpusMatch,
        ];
    }

    private function signal(string $code, array $weights, array $evidence): array
    {
        $strong = ['declaration_vs_paste', 'paste_without_edits', 'watermark_canary_hit', 'watermark_vs_declaration', 'all_tests_after_single_paste'];

        return [
            'code' => $code,
            'weight' => $weights[$code] ?? 10,
            'strength' => in_array($code, $strong, true) ? 'strong' : 'medium',
            'evidence' => $evidence,
        ];
    }

    private function looksGenerated(string $code, string $language): bool
    {
        $needles = [
            'This function',
            'This method',
            'This script',
            'Args:',
            'Returns:',
            'def calculate_total_sum',
            'function calculateTotalSum',
            'Calculate the total sum',
            'calculates the sum of all',
            'Sure! Here',
            'Here\'s a clean implementation',
            'Let me know if you need',
            'process_data',
            'result_value',
            '@param {number[]}',
            'array<int, int|float>',
        ];
        foreach ($needles as $needle) {
            if (stripos($code, $needle) !== false) {
                return true;
            }
        }

        if ($language === 'python') {
            if (preg_match('/"""[\s\S]{40,}"""/', $code) && preg_match('/\bArgs:\b|\bReturns:\b/', $code)) {
                return true;
            }
            if (str_contains($code, 'from typing import') && preg_match('/def \w+\([^)]*:\s*List\[/', $code)) {
                return true;
            }
        }

        if ($language === 'javascript' && preg_match('/\/\*\*[\s\S]*@param[\s\S]*@returns/', $code)) {
            return true;
        }

        if ($language === 'php' && preg_match('/\/\*\*[\s\S]*@param[\s\S]*@return/', $code)) {
            return true;
        }

        return false;
    }
}
