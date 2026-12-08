<?php

namespace App\Services\Runner;

use Symfony\Component\Process\Exception\ProcessTimedOutException;
use Symfony\Component\Process\Process;

/** Ejecuta el programa del ejercicio en el runtime que pide el lenguaje. */
final class ProcessCodeRunner implements CodeRunner
{
    public function execute(string $language, string $code, array $tests, int $timeLimitMs): array
    {
        $started = hrtime(true);
        $binary = $this->binary($language);
        if ($binary === null) {
            return $this->empty($language, $language === '' || ! in_array($language, ['python', 'javascript', 'php'], true)
                ? 'language_unsupported'
                : 'runtime_missing');
        }

        $dir = sys_get_temp_dir().DIRECTORY_SEPARATOR.'ilia-run-'.bin2hex(random_bytes(6));
        mkdir($dir);
        $file = $dir.DIRECTORY_SEPARATOR.'main'.match ($language) {
            'python' => '.py',
            'javascript' => '.js',
            default => '.php',
        };
        file_put_contents($file, $language === 'php' && ! str_starts_with(ltrim($code), '<?') ? "<?php\n".$code : $code);

        $results = [];
        $passed = 0;
        $failed = 0;
        $timedOut = false;
        $stdoutAll = '';
        $stderrAll = '';
        $cases = $tests === [] ? [['id' => 0, 'stdin' => '', 'expected_stdout' => null, 'visibility' => 'public', 'name' => 'ejecución']] : $tests;

        foreach ($cases as $test) {
            $command = $language === 'php' ? [$binary, $file] : [$binary, $file];
            $process = new Process([$binary, $file], $dir, ['PYTHONIOENCODING' => 'utf-8', 'PYTHONNOUSERSITE' => '1'], $test['stdin'] ?? '', max(1, $timeLimitMs) / 1000);
            $out = '';
            try {
                $process->run();
                $out = $this->normalize($process->getOutput());
            } catch (ProcessTimedOutException) {
                $timedOut = true;
                $process->stop(0);
            }
            $out = $out !== '' ? $out : $this->normalize($process->getOutput());
            $stdoutAll .= $out;
            $stderrAll .= $process->getErrorOutput();
            $expected = array_key_exists('expected_stdout', $test) && $test['expected_stdout'] !== null
                ? $this->normalize((string) $test['expected_stdout'])
                : null;
            $ok = $expected === null ? $process->isSuccessful() && ! $timedOut : $out === $expected && $process->isSuccessful();
            $ok ? $passed++ : $failed++;
            $results[] = [
                'id' => $test['id'] ?? 0,
                'name' => $test['name'] ?? 'caso',
                'visibility' => $test['visibility'] ?? 'public',
                'passed' => $ok,
                'stdout' => ($test['visibility'] ?? 'public') === 'hidden' ? '' : $out,
            ];
            if ($timedOut) {
                break;
            }
        }

        $this->wipe($dir);

        return [
            'status' => $timedOut ? 'timed_out' : ($failed === 0 ? 'passed' : 'failed'),
            'language' => $language,
            'timed_out' => $timedOut,
            'duration_ms' => (int) ((hrtime(true) - $started) / 1_000_000),
            'passed' => $passed,
            'failed' => $failed,
            'stdout' => mb_substr($stdoutAll, 0, 4000),
            'stderr' => mb_substr($stderrAll, 0, 4000),
            'results' => $results,
        ];
    }

    private function binary(string $language): ?string
    {
        $candidates = match ($language) {
            'python' => array_values(array_filter(array_merge([
                getenv('PYTHON_BINARY') ?: null,
            ], PHP_OS_FAMILY === 'Windows' ? [
                (is_string(getenv('LOCALAPPDATA')) ? getenv('LOCALAPPDATA') : '').'\\Programs\\Python\\Python312\\python.exe',
                (is_string(getenv('LOCALAPPDATA')) ? getenv('LOCALAPPDATA') : '').'\\Programs\\Python\\Python311\\python.exe',
                'C:\\Python312\\python.exe',
                'py',
                'python',
                'python3',
            ] : ['python3', 'python']))),
            'javascript' => ['node'],
            'php' => [PHP_BINARY],
            default => [],
        };
        foreach ($candidates as $candidate) {
            if (is_file($candidate)) {
                return $candidate;
            }
            if ($candidate === PHP_BINARY && is_file($candidate)) {
                return $candidate;
            }
            $probe = new Process(PHP_OS_FAMILY === 'Windows' ? ['where', $candidate] : ['which', $candidate]);
            $probe->run();
            if ($probe->isSuccessful()) {
                $line = trim(strtok($probe->getOutput(), "\r\n") ?: '');
                // En Windows, el stub de Microsoft Store a veces aparece primero y no ejecuta.
                if ($line !== '' && (! str_contains(strtolower($line), 'windowsapps') || is_file($line))) {
                    if (str_contains(strtolower($line), 'windowsapps')) {
                        continue;
                    }

                    return $line;
                }
            }
        }

        return null;
    }

    private function normalize(string $text): string
    {
        return trim(str_replace("\r\n", "\n", $text));
    }

    private function wipe(string $dir): void
    {
        foreach (glob($dir.DIRECTORY_SEPARATOR.'*') ?: [] as $file) {
            @unlink($file);
        }
        @rmdir($dir);
    }

    private function empty(string $language, string $error): array
    {
        return [
            'status' => 'error', 'language' => $language, 'timed_out' => false,
            'duration_ms' => 0, 'passed' => 0, 'failed' => 0, 'results' => [],
            'stdout' => '', 'stderr' => '', 'error' => $error,
        ];
    }
}
