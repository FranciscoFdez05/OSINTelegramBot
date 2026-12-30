# Documentación de OSINTelegramBot

[English](DOCUMENTATION.en.md) · [Volver al README](README.md)

Detalles de funcionamiento, configuración y desarrollo de la versión 0.9.1. Para instalarlo y empezar a usarlo, sigue el [README](README.md).

## Índice

- [Arquitectura](#arquitectura)
- [Estructura de carpetas](#estructura-de-carpetas)
- [Funcionamiento del bot](#funcionamiento-del-bot)
- [Herramientas](#herramientas)
- [Panel web](#panel-web)
- [Configuración](#configuración)
- [Formatos de datos](#formatos-de-datos)
- [API del panel](#api-del-panel)
- [Docker](#docker)
- [Actualización](#actualización)
- [Pruebas](#pruebas)
- [Publicación](#publicación)

## Arquitectura

Todo se ejecuta en un solo proceso de Python:

- **Bot:** `main.py` recibe los mensajes por *polling* con `python-telegram-bot`. No necesita abrir puertos para Telegram.
- **Herramientas:** cada comando lanza un programa externo en otro hilo, para no bloquear a los demás usuarios.
- **Panel:** servidor HTTP de la librería estándar, en un hilo propio. Usa funciones que le pasa `main.py` para leer y cambiar usuarios y token.

El panel arranca antes que el bot. Si falta el token, el proceso queda a la espera de que se configure en el panel. Si además el panel está desactivado, termina con código 1.

## Estructura de carpetas

| Ruta | Contenido |
|---|---|
| `main.py` | Bot, permisos, cola, caché, historial y arranque |
| `version.py` | Número de versión, única fuente |
| `utilitis/` | Un módulo por herramienta |
| `utilitis/common.py` | Validación, tiempos límite y ejecución de procesos |
| `webpanel/server.py` | Servidor y API del panel |
| `webpanel/index.html` | Interfaz del panel |
| `webpanel/audit.py` | Registro de auditoría |
| `webpanel/stats.py` | Estadísticas |
| `webpanel/updater.py` | Actualización desde el panel |
| `config/` | Credenciales y estadísticas. Solo se versionan los ejemplos |
| `log/` | Registros y el módulo `logEvent.py` |
| `tests/` | Pruebas |
| `release/` | Paquete para instalar sin clonar y prueba de la imagen |
| `.github/workflows/` | CI y publicación |

## Funcionamiento del bot

### Permisos

Un filtro previo revisa cada mensaje. Si el ID no está en `usersIDs.txt`, el bot no responde: solo anota el contacto, que aparece en el panel para poder autorizarlo.

Los administradores son los IDs de `adminIDs.txt` o, si no existe o está vacío, el primero de `usersIDs.txt`. La lista se calcula al arrancar. Un administrador también debe figurar en `usersIDs.txt`, porque el filtro previo solo mira esa lista. No se le puede quitar con `/deluser` ni desde el panel: hay que editar los ficheros y reiniciar.

`/adduser`, `/deluser` y el panel escriben en `usersIDs.txt`, así que los cambios se conservan al recrear el contenedor. También actualizan el menú de comandos de Telegram de ese usuario.

### Recorrido de un comando

1. Si falta el argumento, el bot lo pide y espera el siguiente mensaje.
2. Si el usuario ya tiene un comando en curso, se rechaza el nuevo.
3. Si es una herramienta pesada y no quedan plazas, espera en cola.
4. Si la misma consulta está en caché, se responde con ella.
5. Se valida el argumento y se ejecuta la herramienta. El mensaje de progreso se actualiza cada 5 segundos.
6. Se guarda el resultado en las estadísticas y en la auditoría, y se envía.

`/cancel` termina el proceso y sus hijos, o saca el comando de la cola.

### Envío de resultados

| Tamaño de la salida | Formato |
|---|---|
| Cabe en un mensaje (3800 caracteres, con la cabecera) | Sustituye al mensaje de progreso |
| Hasta 6000 caracteres | Varios mensajes numerados |
| Más de 6000 caracteres | Resumen con las 15 primeras líneas y un fichero `.txt` |

Antes se quitan los códigos de color del terminal y los anuncios de algunas herramientas. La salida se corta en 1 MB, o en 5 MB para sherlock y maigret.

### Sugerencias por tipo de objetivo

| Tipo | Botones |
|---|---|
| Dominio | whois, dns, whatweb, sslscan, harvester, recon |
| IP | whois, ipinfo, nmap |
| Email | holehe, h8mail, emailrep |
| Teléfono | phone |
| URL | whatweb, waf, sslscan, nikto, gobuster |

Telegram limita los datos de un botón a 64 bytes, así que no aparecen con objetivos muy largos.

### Historial y caché

- `/history` muestra las 8 últimas consultas distintas del usuario, leídas de la auditoría.
- La caché guarda en memoria hasta 200 resultados correctos (código 0) y la comparten todos los usuarios. Se vacía al reiniciar.

### Metadatos EXIF

El bot descarga el archivo a una carpeta temporal, lo analiza con exiftool y lo borra. Se omiten los datos del fichero temporal. Si hay coordenadas GPS, añade un enlace a Google Maps.

## Herramientas

| Comando | Programa y opciones | Tiempo límite | Pesada |
|---|---|---|---|
| `/whois` | `whois` | 20 s | No |
| `/dns` | `dig +nocmd +noall +answer` | 15 s | No |
| `/ipinfo` | `curl` a ipinfo.io | 12 s | No |
| `/nmap` | `nmap -Pn -T4 --top-ports 100 -sV --version-light` | 180 s | Sí |
| `/gobuster` | `gobuster dir -t 20 --timeout 10s` | 180 s | Sí |
| `/harvester` | `theHarvester -b bing,duckduckgo,baidu,hackertarget,crtsh -l 200` | 120 s | Sí |
| `/dnsrecon` | `dnsrecon -t std,brt,srv,axfr` | 90 s | Sí |
| `/recon` | whois, dns, dnsrecon, whatweb y sslscan, uno tras otro | El de cada una | Sí |
| `/whatweb` | `whatweb --color=never -a 3` | 30 s | No |
| `/nikto` | `nikto -nointeractive -maxtime 90s` | 120 s | Sí |
| `/sslscan` | `sslscan --no-colour` | 30 s | No |
| `/waf` | `wafw00f` | 30 s | No |
| `/sherlock` | `sherlock --timeout 10 --print-found` | 180 s | Sí |
| `/maigret` | `maigret --no-color --timeout 10` | 300 s | Sí |
| `/holehe` | `holehe` | 120 s | Sí |
| `/h8mail` | `h8mail -t` | 60 s | Sí |
| `/emailrep` | `curl` a emailrep.io | 15 s | No |
| `/phone` | `phoneinfoga scan -n` | 30 s | No |
| EXIF | `exiftool -a -u -G1` | 30 s | No |

Los tiempos límite se cambian en `utilitis/common.py`. `/gobuster` usa la primera lista de palabras que encuentre; en la imagen, `/usr/share/dirb/wordlists/common.txt`.

theHarvester se instala desde GitHub en `/opt/theharvester`, un entorno propio, porque sus dependencias chocan con las de otras herramientas. Se usa la 4.8.0, la última que admite Python 3.11, con `pycares` anterior a la 5. La versión se cambia con `THEHARVESTER_VERSION` en el `Dockerfile`.

### Validación y ejecución

- Solo se acepta un argumento, que no puede empezar por `-`.
- Dominios, IP, URL, correos, usuarios y teléfonos tienen cada uno su validador. Los teléfonos van en formato internacional. No se admiten rangos de IP.
- Las URL deben ser `http` o `https`, sin usuario ni contraseña. Si falta el protocolo, se añade `http://`.
- Los programas se lanzan sin intérprete de comandos y solo reciben las variables `PATH` y `LC_ALL`.

| Código | Significado |
|---|---|
| `0` | Correcto |
| `124` | Tiempo agotado. Se envía lo que hubiera salido |
| `130` | Cancelado |
| Otro | El que devuelve la herramienta |

### Añadir una herramienta

1. Crea `utilitis/NOMBRE.py` con `nombre`, `usage` y una función `run(args)` que devuelva la salida y el código. Usa los validadores y `ejecutar` de `common.py`.
2. Pon su tiempo límite en `timeouts`, en `common.py`.
3. En `main.py`, añádela a `commandHandlers`, a `menuComandos` y al texto de `/start`. Si es pesada, también a `comandosPesados`.
4. Añade el programa al `Dockerfile` o a `requirements.txt`, y a `docker-entrypoint.sh`.

## Panel web

| Sección | Contenido |
|---|---|
| **Rendimiento** | Tiempo activo, ejecuciones, éxito y tiempo medio, en total y por comando |
| **Usuarios** | Autorizados y contactos sin acceso, con botones para autorizar o quitar |
| **Token del bot** | Token enmascarado y formulario para cambiarlo |
| **Actividad reciente** | Los 50 últimos contactos y comandos |
| **Auditoría** | Los 500 últimos eventos, con búsqueda y filtros |

Se actualiza cada 10 segundos. Un token nuevo se aplica al pulsar **Reiniciar bot**.

### Contraseña

Se busca en este orden:

1. La variable `PANEL_PASSWORD`.
2. El fichero `config/panelPassword.txt`.
3. Si no hay ninguna, se genera una, se muestra una vez en la consola y se guarda su hash en ese fichero.

El fichero solo guarda un hash PBKDF2-SHA256 con 600 000 iteraciones. Para cambiar la contraseña, escribe la nueva en texto plano y reinicia: se convierte sola.

### Protección

- Tras varios fallos en 15 minutos, la IP queda bloqueada un tiempo.
- La sesión dura 8 horas y se pierde al reiniciar. La cookie es `HttpOnly` y `SameSite=Strict`.
- Las peticiones POST exigen la cabecera `X-Panel: 1`, que un formulario de otro sitio no puede enviar.
- Si usas un proxy inverso con HTTPS, activa `PANEL_TRUST_PROXY` y haz que envíe `X-Forwarded-Proto: https`, para que la cookie lleve `Secure`. Actívala solo si el panel no es accesible sin pasar por el proxy: la IP se toma de una cabecera que un cliente directo podría falsificar.

## Configuración

### Ficheros

| Fichero | Uso |
|---|---|
| `config/botToken.txt` | Token del bot. Solo se lee la primera línea |
| `config/usersIDs.txt` | IDs autorizados, uno por línea o separados por comas. `#` al inicio de la línea la convierte en comentario |
| `config/adminIDs.txt` | Opcional. IDs de administradores, con el mismo formato |
| `config/panelPassword.txt` | Hash de la contraseña del panel, si no se usa `PANEL_PASSWORD` |
| `config/stats.json` | Estadísticas. Lo crea el bot |

### Variables de entorno

| Variable | Por defecto | Uso | Se lee de `.env` |
|---|---|---|---|
| `PANEL_USER` | Vacía | Usuario del panel. Vacía: solo contraseña | Sí |
| `PANEL_PASSWORD` | Vacía | Contraseña del panel | Sí |
| `PANEL_PORT` | `6050` | Puerto del panel | Sí |
| `PANEL_HOST` | `0.0.0.0` | Dirección en la que escucha | No |
| `PANEL_ENABLED` | `1` | `0` desactiva el panel | No |
| `PANEL_MAX_FAILS` | `5` | Fallos de acceso antes de bloquear la IP | No |
| `PANEL_LOCKOUT` | `900` | Segundos de bloqueo | No |
| `PANEL_TRUST_PROXY` | `0` | `1` toma la IP del cliente de `X-Forwarded-For` | No |
| `PANEL_COOKIE_SECURE` | `auto` | `1` siempre marca la cookie como `Secure`, `0` nunca, `auto` según `X-Forwarded-Proto` | No |
| `MAX_HEAVY_JOBS` | `3` | Herramientas pesadas a la vez | No |
| `CACHE_TTL` | `300` | Segundos que se reutiliza un resultado. `0` desactiva la caché | No |
| `CONFIG_DIR` | `config` | Carpeta de configuración. En Docker, `/app/config` | No |
| `UPDATE_BRANCH` | `main` | Rama donde se consulta la última versión | No |

Los ficheros de Compose solo pasan al contenedor las variables marcadas con «Sí». Para cambiar las demás, crea `docker-compose.override.yml` junto a `docker-compose.yml`. Compose lo aplica solo, y no se pierde al actualizar:

```yaml
services:
  bot:
    environment:
      - MAX_HEAVY_JOBS=2
      - CACHE_TTL=600
```

Aplica el cambio con `docker compose up -d` si usas la imagen publicada, o con `./docker-up.sh` si usas el clon.

Si desactivas el panel en Docker, el contenedor aparecerá como `unhealthy`, porque la comprobación de salud consulta el panel. `docker-update.sh` lo tomaría por un fallo y volvería a la versión anterior.

`PROJECT_DIR`, `PUID`, `PGID`, `BOT_VERSION`, `BOT_IMAGE` e `INSTALL_MODE` las gestionan los scripts y Compose. La zona horaria del contenedor es `Europe/Madrid`.

## Formatos de datos

### `log/audit.jsonl`

Un objeto JSON por línea. Se anotan las herramientas ejecutadas, los análisis EXIF, los comandos de administración y los contactos no autorizados:

```json
{"t": 1767100000, "user": 123456789, "username": "ejemplo", "cmd": "whois", "args": ["example.com"], "result": "ok", "exit": 0, "seconds": 1.42}
```

| Campo | Contenido |
|---|---|
| `t` | Fecha en segundos Unix |
| `user`, `username` | ID y nombre de usuario de Telegram |
| `cmd`, `args` | Comando y hasta 10 argumentos |
| `result` | `ok`, `error`, `cancelado`, `ignorado` (no autorizado) o `denegado` (no es administrador) |
| `exit`, `seconds` | Código y duración, si los hay. La duración es 0 si salió de la caché |

Al superar 5 MB pasa a `audit.jsonl.1`, que sustituye al anterior.

### Otros ficheros

| Fichero | Contenido |
|---|---|
| `config/stats.json` | Objetos `users` y `commands`, y la lista `recent` |
| `log/logsFile.log` | Registro de texto: `FECHA \| mensaje`. No se rota |
| `log/update.log` | Salida de la última actualización lanzada desde el panel |

## API del panel

Usa JSON. Salvo `/`, `/api/health` y `/api/login`, todo exige la cookie de sesión `sid`. Las peticiones POST deben llevar `X-Panel: 1` y su cuerpo se lee hasta 4096 bytes.

| Método y ruta | Cuerpo | Uso |
|---|---|---|
| `GET /` | | Página del panel |
| `GET /api/health` | | Estado y versión |
| `GET /api/state` | | Usuarios, token enmascarado, rendimiento y auditoría |
| `GET /api/update` | | Versión instalada, última y estado de la actualización. `?force=1` ignora la caché de 10 minutos |
| `POST /api/login` | `user`, `password` | Inicia sesión |
| `POST /api/logout` | | Cierra la sesión |
| `POST /api/users/add` | `id` | Autoriza a un usuario |
| `POST /api/users/del` | `id` | Quita a un usuario que no sea administrador |
| `POST /api/token` | `token` | Guarda el token |
| `POST /api/restart` | | Reinicia el bot |
| `POST /api/update/start` | | Inicia la actualización |

Los errores devuelven `{"error": "mensaje"}`:

| Código | Motivo |
|---|---|
| `400` | Dato no válido |
| `401` | Sin sesión o credenciales incorrectas |
| `403` | Falta `X-Panel` |
| `404` | Ruta inexistente |
| `409` | No se puede actualizar |
| `429` | IP bloqueada. `Retry-After` indica los segundos |

```bash
curl http://localhost:6050/api/health
```

```json
{"ok": true, "version": "0.9.1"}
```

## Docker

La imagen parte de `python:3.11-slim`. Si una herramienta del sistema no se puede instalar, la construcción continúa y `docker-entrypoint.sh` lo reintenta en cada arranque. Las que sigan faltando se avisan en el registro y el bot arranca igualmente.

| | Imagen publicada | Clon |
|---|---|---|
| Fichero de Compose | `release/docker-compose.yml` | `docker-compose.yml` |
| Imagen | `ghcr.io/franciscofdez05/osintelegrambot` | `osintelegrambot`, construida en el servidor |
| Volúmenes | `config/` y `log/` | Los mismos, la carpeta del proyecto y el socket de Docker |
| Actualizar desde el panel | No | Sí, con `docker-up.sh` |

La comprobación de salud consulta `/api/health` cada 5 segundos. El token, los IDs y `.env` están excluidos de la imagen.

Para construir a mano con la última imagen base de Python:

```bash
docker compose build --pull
```

## Actualización

### Desde el clon

`docker-update.sh` se ejecuta sin `sudo` y necesita `.env`, que crea `docker-up.sh`:

1. Se detiene si hay cambios locales en ficheros versionados.
2. Descarga los cambios con `git pull --ff-only`.
3. Construye la imagen etiquetada con la versión nueva.
4. Recrea el contenedor y espera hasta 90 segundos a que esté sano.
5. Si falla, vuelve a la imagen de la versión anterior. El código queda actualizado, y el script indica cómo deshacerlo.

Con `./docker-update.sh --sin-pull` reconstruye sin descargar nada. La vuelta atrás necesita que la versión anterior tenga su propia imagen etiquetada: no sirve si solo cambia el código y no el número de versión.

El botón **Actualizar** lanza el mismo script en un contenedor auxiliar, `osintelegrambot-updater`, porque el del bot se recrea durante el proceso.

### Desde la imagen publicada

Cada paquete `.tar.gz` fija su versión de la imagen. Extrae el nuevo encima y ejecuta:

```bash
docker compose pull
docker compose up -d
```

## Pruebas

```bash
pip install "python-telegram-bot>=20.0"
python -m unittest discover -s tests -v
for f in *.sh release/*.sh; do sh -n "$f"; done
```

Cubren la versión y el CHANGELOG, los validadores, la ejecución con tiempo límite, el acceso al panel, el actualizador y la gestión de usuarios. No tocan la configuración ni los registros reales. En Windows se omite la prueba de ejecución.

La CI se ejecuta en cada subida a `main` y en cada pull request. Además construye la imagen en x64 y ARM64 y la prueba con:

```bash
sh release/probar-imagen.sh VERSION IMAGEN
```

El script comprueba que la imagen no contiene secretos y que theHarvester arranca, crea el paquete, lo arranca y verifica la salud y la versión. Usa el nombre de contenedor `osintelegrambot` y el puerto 6050, así que no lo ejecutes donde ya esté el bot en marcha.

## Publicación

Al subir una etiqueta `vX.Y.Z`, `release.yml`:

1. Comprueba que la etiqueta coincide con `version.py` y que el CHANGELOG tiene esa sección. Si no, se detiene.
2. Pasa toda la CI.
3. Construye, prueba y sube la imagen de cada arquitectura.
4. Las une en la etiqueta `X.Y.Z` de `ghcr.io/franciscofdez05/osintelegrambot`.
5. Crea la release en borrador con las notas del CHANGELOG, el `.tar.gz` y `SHA256SUMS`.

Revisa el borrador y publícalo. Entonces `docker-latest.yml` mueve `latest` a esa versión, si es la más reciente.

También puedes crear la release desde la web de GitHub con una etiqueta nueva. Márcala como *pre-release*: el proceso la completa y, cuando termine bien, quitas tú la marca.

Para crear solo el paquete, en `dist/`:

```bash
sh release/empaquetar.sh 0.9.1 ghcr.io/franciscofdez05/osintelegrambot
```
