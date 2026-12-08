<?php

namespace App\Services\Runner;

use Illuminate\Support\Facades\Http;

final class HttpCodeRunner implements CodeRunner
{
    public function execute(string $language, string $code, array $tests, int $timeLimitMs): array
    {
        try {
            $response = Http::timeout(max(5, (int) ceil($timeLimitMs / 1000) + 2))
                ->withToken((string) config('code_runner.token'))
                ->post(rtrim((string) config('code_runner.url'), '/').'/v1/execute', [
                    'language' => $language,
                    'code' => $code,
                    'tests' => $tests,
                    'limits' => ['time_ms' => $timeLimitMs],
                ]);
        } catch (\Throwable) {
            return [
                'status' => 'error', 'language' => $language, 'timed_out' => false,
                'duration_ms' => 0, 'passed' => 0, 'failed' => 0, 'results' => [],
                'stdout' => '', 'stderr' => '', 'error' => 'runner_unavailable',
            ];
        }

        if ($response->status() === 400) {
            return [
                'status' => 'error', 'language' => $language, 'timed_out' => false,
                'duration_ms' => 0, 'passed' => 0, 'failed' => 0, 'results' => [],
                'stdout' => '', 'stderr' => '', 'error' => 'language_unsupported',
            ];
        }

        return $response->json() + ['stdout' => '', 'stderr' => ''];
    }
}
