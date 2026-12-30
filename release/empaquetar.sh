#!/usr/bin/env sh
# Crea dist/osintelegrambot-docker-<versión>.tar.gz, para instalar sin clonar el repositorio.
# Uso: sh release/empaquetar.sh <versión> <imagen sin etiqueta>
set -e
cd "$(dirname "$0")/.."

VERSION="$1"
IMAGEN="$2"
[ -n "$VERSION" ] && [ -n "$IMAGEN" ] || { echo "Uso: $0 <versión> <imagen>" >&2; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
destino="$tmp/osintelegrambot"
mkdir -p "$destino/config" "$destino/log" dist

for f in docker-compose.yml LEEME.md; do
    sed -e "s|__VERSION__|$VERSION|g" -e "s|__IMAGEN__|$IMAGEN|g" "release/$f" > "$destino/$f"
done
cp .env.example LICENSE THIRD-PARTY-NOTICES.txt "$destino/"
cp config/*.example "$destino/config/"

paquete="dist/osintelegrambot-docker-$VERSION.tar.gz"
tar -czf "$paquete" -C "$tmp" osintelegrambot
echo "Creado $paquete"
