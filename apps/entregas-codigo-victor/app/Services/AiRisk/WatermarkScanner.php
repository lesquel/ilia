<?php

namespace App\Services\AiRisk;

use Illuminate\Support\Facades\Http;

final class WatermarkScanner
{
    /** @param  list<array{kind:string, payload:string}>  $marks */
    public function scan(string $code, string $language, array $history, array $marks): array
    {
        $hits = [];
        $blob = $code."\n".implode("\n", array_map(fn ($step) => (string) ($step['code'] ?? ''), $history));

        foreach ($marks as $mark) {
            if (($mark['kind'] ?? '') !== 'canary_token') {
                continue;
            }
            $token = (string) $mark['payload'];
            if ($token !== '' && str_contains($blob, $token)) {
                $where = str_contains($code, $token) ? 'code' : 'history';
                $hits[] = ['code' => 'watermark_canary_hit', 'evidence' => ['token' => $token, 'where' => $where]];
            }
        }

        $artifacts = [
            '```',
            'Here is a Python solution',
            'Here is a JavaScript solution',
            'Sure, I can help',
            'Certainly! Here',
        ];
        foreach ($artifacts as $artifact) {
            if (stripos($blob, $artifact) !== false) {
                $hits[] = ['code' => 'watermark_tool_artifact', 'evidence' => ['fragment' => $artifact, 'language' => $language]];
                break;
            }
        }

        if (preg_match('/[\x{200B}\x{200C}\x{200D}\x{FEFF}]/u', $blob)) {
            $hits[] = ['code' => 'watermark_tool_artifact', 'evidence' => ['fragment' => 'zero-width', 'language' => $language]];
        }

        $hits = array_merge($hits, $this->external($code, $language));

        return $hits;
    }

    public function strippedSuspect(string $code, array $history, array $marks): bool
    {
        $largest = 0;
        foreach ($history as $step) {
            if (($step['kind'] ?? '') === 'paste') {
                $largest = max($largest, (int) ($step['pasted_chars'] ?? 0));
            }
        }
        if ($largest < 500) {
            return false;
        }
        foreach ($marks as $mark) {
            if (($mark['kind'] ?? '') === 'canary_token' && ! str_contains($code, (string) $mark['payload']) && str_contains($code, 'def ') === false) {
                return $largest >= 800;
            }
        }

        return false;
    }

    private function external(string $code, string $language): array
    {
        $url = (string) config('ai_risk.external_url');
        if ($url === '') {
            return [];
        }
        try {
            $response = Http::timeout(2)->withToken((string) config('ai_risk.external_key'))
                ->post($url, ['code' => $code, 'language' => $language]);
            if (! $response->ok()) {
                return [];
            }
            $hits = [];
            foreach ($response->json('hits') ?? [] as $hit) {
                $hits[] = [
                    'code' => 'watermark_external',
                    'evidence' => [
                        'provider' => $hit['provider'] ?? 'external',
                        'confidence' => $hit['confidence'] ?? 0,
                    ],
                ];
            }

            return $hits;
        } catch (\Throwable) {
            return [];
        }
    }
}
