# OSINTelegramBot __VERSION__

Instalación con Docker, sin clonar el repositorio. Necesitas Docker con Compose v2.
La imagen sirve para Intel/AMD (amd64) y para ARM de 64 bits (Raspberry Pi con sistema de 64 bits).

## Instalar

1. Crea tu configuración:

   ```bash
   cp .env.example .env
   nano .env        # pon una contraseña en PANEL_PASSWORD
   ```

2. Arranca:

   ```bash
   docker compose up -d
   ```

3. Abre `http://IP_DEL_SERVIDOR:6050`, entra y pon el token del bot (de @BotFather) y tu
   ID de Telegram (de @userinfobot). Pulsa **Reiniciar bot**.

Si lo prefieres, puedes crear los ficheros a mano antes de arrancar: copia los
`config/*.example` sin la terminación `.example` y edítalos.

El panel va por HTTP sin cifrar: úsalo solo en tu red local, no abras el puerto a internet.

## Actualizar

Desde la carpeta que contiene `osintelegrambot/`, extrae encima el `.tar.gz` de la versión
nueva. Tu `.env`, `config/` y `log/` se conservan.

```bash
tar -xzf osintelegrambot-docker-VERSION.tar.gz
cd osintelegrambot
docker compose pull
docker compose up -d
```

Para volver atrás, repite lo mismo con el `.tar.gz` de la versión anterior.

## Ver los logs y parar

```bash
docker compose logs -f
docker compose down
```
