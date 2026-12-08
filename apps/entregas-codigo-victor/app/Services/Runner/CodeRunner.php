<?php

namespace App\Services\Runner;

interface CodeRunner
{
    /**
     * @param  list<array{id:int|string, stdin:string, expected_stdout:string, visibility?:string, name?:string}>  $tests
     * @return array{status:string, language:string, timed_out:bool, duration_ms:int, passed:int, failed:int, results:list<array<string, mixed>>, error?:string}
     */
    public function execute(string $language, string $code, array $tests, int $timeLimitMs): array;
}
