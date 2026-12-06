<?php
// Configuration personnalisée de Roundcube (montée dans /var/roundcube/config)
$config['mail_domain']      = 'webmail.test';      // adresse des nouveaux utilisateurs
$config['product_name']     = 'Webmail DevSecOps';
$config['ip_check']         = true;                // session liée à l'adresse IP du client
$config['session_lifetime'] = 15;                  // déconnexion après 15 min d'inactivité
