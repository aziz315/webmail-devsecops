# Image de base figée : version lisible + digest immuable
FROM roundcube/roundcubemail:1.7.7-fpm@sha256:004bf6fd199a3f67c48dcfc24b40fae9b9fcad1ca60e3513535f7b9e2be325cb

LABEL org.opencontainers.image.title="webmail-roundcube" \
      org.opencontainers.image.source="https://github.com/aziz315/webmail-devsecops"

# Correctifs de sécurité Debian disponibles (ex. OpenSSL)
RUN apt-get update --error-on=any \
 && apt-get upgrade -y --no-install-recommends \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*
