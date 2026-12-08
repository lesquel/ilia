<?php

namespace App\Services\AiRisk;

final class StructuralSimilarity
{
    public function score(string $left, string $right): float
    {
        $a = array_values(array_unique($this->tokens($left)));
        $b = array_values(array_unique($this->tokens($right)));
        if ($a === [] || $b === []) {
            return 0.0;
        }
        $intersection = count(array_intersect($a, $b));
        $union = count(array_unique([...$a, ...$b]));

        return $union === 0 ? 0.0 : $intersection / $union;
    }

    private function tokens(string $code): array
    {
        $code = preg_replace('/[A-Za-z_][A-Za-z0-9_]*/', 'ID', $code) ?? $code;
        preg_match_all('/ID|==|!=|<=|>=|[{}()[\];,+\-*\/=<>]/', $code, $matches);

        return $matches[0];
    }
}
