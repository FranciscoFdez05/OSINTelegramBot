#!/usr/bin/env sh
# Prueba la imagen tal como la usará quien instale desde el .tar.gz: extrae el paquete,
# lo arranca y comprueba salud, versión y que no lleva secretos.
# Uso: sh release/probar-imagen.sh <versión> <imagen sin etiqueta>   (la imagen ya debe existir)
set -e
cd "$(dirname "$0")/.."
VERSION="$1"
IMAGEN="$2"

echo "== Secretos en la imagen"
sobra=$(docker run --rm --entrypoint sh "$IMAGEN:$VERSION" -c '
    find /app \( -name .git -o -name ".env*" -o -name "*.key" -o -name "*.pem" -o -name "*.log" \
        -o -name "*.jsonl" -o -name "*.bak" -o -name "*.example" \)
    find /app/config -type f -size +0')
if [ -n "$sobra" ]; then
    echo "::error::La imagen lleva ficheros que no debería: $(echo "$sobra" | tr '\n' ' ')"
    exit 1
fi

echo "== theHarvester"
if ! docker run --rm --entrypoint theHarvester "$IMAGEN:$VERSION" -h >/dev/null; then
    echo "::error::theHarvester no está o no arranca"
    exit 1
fi

sh release/empaquetar.sh "$VERSION" "$IMAGEN"
dir=$(mktemp -d)
tar -xzf "dist/osintelegrambot-docker-$VERSION.tar.gz" -C "$dir"
cd "$dir/osintelegrambot"
cp .env.example .env
trap 'docker compose down >/dev/null 2>&1 || true' EXIT

echo "== Arranque"
docker compose up -d --pull never
i=0
until [ "$(docker inspect --format '{{.State.Health.Status}}' osintelegrambot)" = healthy ]; do
    i=$((i + 1))
    if [ "$i" -ge 120 ]; then
        docker compose logs --tail 60
        echo "::error::El contenedor no está sano tras 120 s"
        exit 1
    fi
    sleep 1
done
docker compose logs | grep '\[tools\]' || true

respuesta=$(curl -fsS http://127.0.0.1:6050/api/health)
echo "$respuesta"
case "$respuesta" in
    *"\"version\": \"$VERSION\""*) echo "== Correcto: arranca y responde la $VERSION" ;;
    *) echo "::error::La versión que responde no es la $VERSION: $respuesta"; exit 1 ;;
esac
