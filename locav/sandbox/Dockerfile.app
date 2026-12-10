# Imagem CLI do sandbox Locav (Pest / mutation / coverage).
# Problema: compose.slim usava php:8.3-cli sem pdo_pgsql, PCOV, git ou Composer.
# O create falhava no artisan (vendor ausente) e pest --coverage não media.
# Build local no meta — não altera o Dockerfile do LocavApi.
FROM php:8.3-cli-bookworm

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

RUN apt-get update && apt-get install -y --no-install-recommends \
      $PHPIZE_DEPS \
      git \
      unzip \
      libpq-dev \
      libzip-dev \
      libicu-dev \
    && docker-php-ext-install -j"$(nproc)" \
      pdo_pgsql \
      pgsql \
      intl \
      bcmath \
      zip \
      pcntl \
    && pecl install redis pcov \
    && docker-php-ext-enable redis pcov \
    && apt-get purge -y --auto-remove $PHPIZE_DEPS \
    && rm -rf /var/lib/apt/lists/* \
    && php -m | grep -qi pcov \
    && php -m | grep -qi pdo_pgsql \
    && command -v git >/dev/null \
    && command -v composer >/dev/null

ENV COMPOSER_ALLOW_SUPERUSER=1

WORKDIR /work/LocavApi
