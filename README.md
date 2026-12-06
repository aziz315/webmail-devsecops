# webmail-devsecops

Plateforme intégrée DevSecOps + observabilité pour une application Webmail (Roundcube).

| Bloc | Dossier | Contenu |
|---|---|---|
| 1. Développement & sécurité | `.github/`, `security/` | Pipeline CI/CD, SAST, SCA, secrets, DAST, politique de blocage |
| 2. Application | `webmail/` | Roundcube, nginx, PostgreSQL, serveur mail de test |
| 3. Analyse & alerting | `monitoring/` | Prometheus, Loki, Tempo, Grafana, Alertmanager |
