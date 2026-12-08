# Image de base figée : variante non-root officielle, version lisible + digest immuable
FROM roundcube/roundcubemail:1.7.7-fpm-nonroot@sha256:568976e9b0a7416c17175a5186eb924b97f1d1aee70d660423f95f0997eb7c43

LABEL org.opencontainers.image.title="webmail-roundcube" \
      org.opencontainers.image.source="https://github.com/aziz315/webmail-devsecops"

# Root uniquement le temps d'appliquer les correctifs de sécurité Debian
USER root
RUN apt-get update --error-on=any \
 && apt-get upgrade -y --no-install-recommends \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*

# Retour à l'utilisateur non privilégié (www-data)
USER 33:33
