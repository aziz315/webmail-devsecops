<?php
// Configuration personnalisée de Roundcube (montée dans /var/roundcube/config)
$config['mail_domain']      = 'webmail.test';      // adresse des nouveaux utilisateurs
$config['product_name']     = 'Webmail DevSecOps';
$config['ip_check']         = true;                // session liée à l'adresse IP du client
$config['session_lifetime'] = 15;                  // déconnexion après 15 min d'inactivité
$config['session_samesite']  = 'Lax';               // cookie de session protégé contre le CSRF
// Diagnostic (test k6 n°2) : PostgreSQL à 607 % CPU, une connexion + authentification SCRAM par requête.
// Connexions persistantes : chaque worker PHP-FPM réutilise sa connexion (max 20 = pm.max_children).
$config['db_persistent']     = true;
