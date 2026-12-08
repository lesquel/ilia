<?php

namespace App\Services\Runner;

use App\Services\AiRisk\AiRiskAssessor;
use App\Services\AiRisk\ReferenceCorpusMatcher;
use App\Services\AiRisk\StructuralSimilarity;
use Carbon\CarbonInterface;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;

final class SubmissionPipeline
{
    public function __construct(
        private readonly CodeRunner $runner,
        private readonly AiRiskAssessor $assessor = new AiRiskAssessor,
        private readonly StructuralSimilarity $similarity = new StructuralSimilarity,
        private readonly ReferenceCorpusMatcher $corpus = new ReferenceCorpusMatcher,
    ) {}

    public function testsFor(int $exerciseId, bool $includeHidden): array
    {
        return DB::table('exercise_tests')->where('exercise_id', $exerciseId)
            ->when(! $includeHidden, fn ($query) => $query->where('visibility', 'public'))
            ->orderBy('sort')->get()
            ->map(fn ($row) => [
                'id' => $row->id, 'name' => $row->name, 'visibility' => $row->visibility,
                'stdin' => $row->stdin ?? '', 'expected_stdout' => $row->expected_stdout,
            ])->all();
    }

    public function run(object $exercise, int $userId, string $code, ?int $submissionId, bool $includeHidden): array
    {
        $tests = $this->testsFor($exercise->id, $includeHidden);
        if ($tests === []) {
            // Sin casos configurados no se ejecuta código ni se inventa una aprobación.
            return ['error' => null, 'result' => [
                'status' => 'pending_review', 'language' => $exercise->language,
                'timed_out' => false, 'duration_ms' => 0,
                'passed' => 0, 'failed' => 0, 'passed_count' => 0,
                'public_results' => [], 'hidden_failed' => 0, 'error' => null,
                'message' => 'Pendiente de revisión del instructor.',
            ]];
        }
        $key = 'code-runs:'.$userId.':'.now()->toDateString();
        $count = (int) Cache::get($key, 0);
        if ($count >= (int) config('code_runner.daily_runs')) {
            return ['error' => 'run_quota_exceeded', 'status' => 429];
        }
        Cache::put($key, $count + 1, now()->endOfDay());

        $result = $this->runner->execute($exercise->language, $code, $tests, (int) ($exercise->time_limit_ms ?? 3000));
        DB::table('submission_runs')->insert([
            'submission_id' => $submissionId,
            'user_id' => $userId,
            'exercise_id' => $exercise->id,
            'status' => $result['status'],
            'stdout' => $result['stdout'] ?? '',
            'stderr' => $result['stderr'] ?? '',
            'passed' => $result['passed'],
            'failed' => $result['failed'],
            'failed_test_ids' => json_encode(array_values(array_map(
                fn ($row) => $row['id'],
                array_filter($result['results'], fn ($row) => ! $row['passed']),
            )), JSON_THROW_ON_ERROR),
            'timed_out' => $result['timed_out'],
            'duration_ms' => $result['duration_ms'],
            'created_at' => now(),
        ]);

        return ['error' => null, 'result' => $this->forStudent($result)];
    }

    public function assess(int $submissionId, object $exercise, string $code, array $history, string $usage, int $studentId, ?CarbonInterface $submittedAt, array $run, bool $enunciadoCopied = false, ?float $enunciadoCoverage = null): array
    {
        $marks = DB::table('exercise_watermarks')->where('exercise_id', $exercise->id)->where('active', true)
            ->get(['kind', 'payload'])->map(fn ($row) => ['kind' => $row->kind, 'payload' => $row->payload])->all();
        $peer = 0.0;
        $others = DB::table('submissions')->where('exercise_id', $exercise->id)
            ->where('student_id', '!=', $studentId)->where('id', '!=', $submissionId)->pluck('code');
        foreach ($others as $other) {
            $peer = max($peer, $this->similarity->score($code, (string) $other));
        }
        $corpusMatch = $this->corpus->match($code, (string) $exercise->language);
        $opened = DB::table('exercise_views')->where('user_id', $studentId)->where('exercise_id', $exercise->id)->value('opened_at');
        $prior = DB::table('submissions')->where('student_id', $studentId)->where('id', '!=', $submissionId)->orderByDesc('id')->value('history');
        $assessment = $this->assessor->assess([
            'code' => $code,
            'history' => $history,
            'ai_usage' => $usage,
            'language' => $exercise->language,
            'watermarks' => $marks,
            'tests_all_passed' => ($run['failed'] ?? 1) === 0 && ($run['passed'] ?? 0) > 0 && empty($run['timed_out']),
            'peer_similarity' => $peer,
            'corpus_match' => $corpusMatch,
            'enunciado_copied' => $enunciadoCopied,
            'enunciado_copy_coverage' => $enunciadoCoverage,
            'opened_at' => $opened ? \Carbon\CarbonImmutable::parse($opened) : null,
            'submitted_at' => $submittedAt,
            'paste_ratio' => $this->pasteRatio($history),
            'prior_paste_ratio' => $prior ? $this->pasteRatio(json_decode($prior, true) ?: []) : null,
        ]);
        DB::table('submission_ai_assessments')->insert([
            'submission_id' => $submissionId,
            'score' => $assessment['score'],
            'band' => $assessment['band'],
            'signals' => json_encode($assessment['signals'], JSON_THROW_ON_ERROR),
            'version' => $assessment['version'],
            'created_at' => now(),
        ]);

        return $assessment;
    }

    public function publicRisk(array $assessment): array
    {
        $labels = [
            'declaration_vs_paste' => 'La declaración no coincide con un pegado grande.',
            'paste_without_edits' => 'Hubo un pegado grande y casi ninguna edición después.',
            'watermark_canary_hit' => 'El código conserva una marca del enunciado.',
            'watermark_vs_declaration' => 'La declaración no coincide con una marca detectada.',
            'all_tests_after_single_paste' => 'Los casos pasaron tras un único pegado.',
            'style_llm' => 'El estilo se parece al de un generador.',
            'corpus_ai_match' => 'El código se parece a ejemplos típicos de IA del corpus de referencia.',
            'enunciado_copied' => 'Se copió casi todo el enunciado antes de entregar.',
            'watermark_tool_artifact' => 'Quedó un resto típico de un chat de IA.',
            'structural_clone' => 'La forma del código se parece a otra entrega.',
            'watermark_stripped_suspect' => 'Un pegado grande parece haber quitado una marca.',
            'fast_submit' => 'La entrega llegó muy rápido después de abrir la tarea.',
            'style_shift' => 'El modo de escribir cambió respecto de entregas anteriores.',
            'watermark_external' => 'Un detector externo marcó el texto.',
        ];
        $reasons = [];
        foreach ($assessment['signals'] as $signal) {
            $reasons[] = $labels[$signal['code']] ?? 'Hay una señal para revisar con el instructor.';
        }

        return ['band' => $assessment['band'], 'reasons' => array_values(array_unique($reasons))];
    }

    private function forStudent(array $result): array
    {
        $public = [];
        $hiddenFailed = 0;
        foreach ($result['results'] as $row) {
            if (($row['visibility'] ?? 'public') === 'hidden') {
                $hiddenFailed += $row['passed'] ? 0 : 1;
                continue;
            }
            $public[] = ['name' => $row['name'], 'passed' => $row['passed'], 'stdout' => $row['stdout'] ?? ''];
        }

        return [
            'status' => $result['status'],
            'language' => $result['language'],
            'timed_out' => $result['timed_out'],
            'duration_ms' => $result['duration_ms'],
            'passed' => $result['passed'],
            'failed' => $result['failed'],
            'public_results' => $public,
            'hidden_failed' => $hiddenFailed,
            'error' => $result['error'] ?? null,
            'failed' => $result['failed'],
            'passed_count' => $result['passed'],
        ];
    }

    private function pasteRatio(array $history): float
    {
        if ($history === []) {
            return 0.0;
        }
        $pastes = count(array_filter($history, fn ($step) => ($step['kind'] ?? '') === 'paste'));

        return $pastes / count($history);
    }
}
