<?php
declare(strict_types=1);
// Page de diagnostic réseau : ping d'une adresse IP
header('Content-Type: text/html; charset=utf-8');

$host = $_GET['host'] ?? '127.0.0.1';

// 1. Validation stricte : uniquement une adresse IP
if (!filter_var($host, FILTER_VALIDATE_IP)) {
    http_response_code(400);
    echo 'Adresse IP invalide';
    exit;
}

// 2. Échappement de l'argument shell
$output = shell_exec('ping -c 1 -W 1 ' . escapeshellarg($host));

// 3. Échappement HTML de tout ce qui est affiché
echo '<h1>Diagnostic réseau</h1>';
echo '<p>Cible : ' . htmlspecialchars($host, ENT_QUOTES, 'UTF-8') . '</p>';
echo '<pre>' . htmlspecialchars((string) $output, ENT_QUOTES, 'UTF-8') . '</pre>';
