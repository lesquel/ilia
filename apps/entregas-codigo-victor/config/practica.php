<?php

return [
    // ILIA_WEB_ORIGIN may be a comma-separated list (CORS); redirects use the first entry.
    'ilia_origin' => trim(explode(',', env('ILIA_WEB_ORIGIN', 'http://localhost:8081'))[0]),
    'student_password' => env('PRACTICA_STUDENT_PASSWORD'),
    'instructor_password' => env('PRACTICA_INSTRUCTOR_PASSWORD'),
];
