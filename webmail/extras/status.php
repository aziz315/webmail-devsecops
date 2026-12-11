<?php
// Page de diagnostic réseau - VERSION VULNERABLE (demo)
$db_password = "Dem0-P@ssw0rd-2026";
$host = $_GET['host'] ?? '127.0.0.1';
echo "<pre>" . shell_exec("ping -c 1 " . $host) . "</pre>";
