<p align="center">
	<a href="README.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-238636?style=for-the-badge" alt="Español (idioma actual)" /></a>
	<a href="README.en.md"><img src="https://img.shields.io/badge/English-30363D?style=for-the-badge" alt="Read in English" /></a>
</p>

<h1 align="center">OSINTelegramBot</h1>

<p align="center">
	<a href="https://github.com/FranciscoFdez05/OSINTelegramBot/releases/latest"><img src="https://img.shields.io/badge/versi%C3%B3n-0.9.1-3DDC97" alt="Versión 0.9.1" /></a>
	<a href="https://github.com/FranciscoFdez05/OSINTelegramBot/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/FranciscoFdez05/OSINTelegramBot/ci.yml?branch=main&label=CI&logo=github" alt="Estado de la CI" /></a>
	<a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-blue" alt="Licencia MIT" /></a>
</p>

<p align="center">
	<img src="https://img.shields.io/badge/Linux-compatible-E95420" alt="Compatible con Linux" />
	<img src="https://img.shields.io/badge/arquitectura-x64%20%7C%20ARM64-6E7681" alt="Arquitecturas x64 y ARM64" />
	<img src="https://img.shields.io/badge/Python-3.11-3776AB" alt="Python 3.11" />
	<img src="https://img.shields.io/badge/Docker-Compose-2496ED" alt="Docker Compose" />
	<img src="https://img.shields.io/badge/Telegram-bot-26A5E4" alt="Bot de Telegram" />
</p>

OSINTelegramBot es un bot de Telegram para ejecutar herramientas OSINT en tu propio servidor y recibir el resultado en el chat. Está pensado para quien investiga dominios, IP, usuarios, correos o teléfonos y quiere hacerlo desde el móvil, solo con las personas que autorice. Incluye un panel web para gestionar usuarios, token y actividad.

> [!NOTE]
> OSINTelegramBot es un proyecto independiente. No es un producto oficial de Telegram ni está respaldado por esa empresa.

<p align="center">
	<img src="assets/preview.png" alt="Panel web de OSINTelegramBot con el rendimiento y los usuarios" width="840" />
</p>

## ✨ Características ✨

- **Acceso restringido:** solo responde a los IDs de Telegram autorizados. A los demás los ignora sin contestar.
- **18 comandos** de red, web, usuarios, correo y teléfono, más los metadatos EXIF de fotos y documentos.
- **Informe único:** `/recon` reúne whois, dns, dnsrecon, whatweb y sslscan sobre un dominio.
- **Botones para seguir investigando:** cada resultado ofrece otras herramientas para el mismo objetivo. Si envías un email, IP, dominio, URL o teléfono sin comando, el bot sugiere cuáles usar.
- **Progreso y cancelación:** el mensaje muestra el tiempo transcurrido y `/cancel` detiene el proceso.
- **Resultados cómodos de leer:** los mensajes largos se dividen y las salidas de más de 6000 caracteres llegan como `.txt` con un resumen.
- **Cola y caché:** un trabajo por usuario, un máximo de herramientas pesadas a la vez y reutilización de consultas recientes.
- **Ejecución controlada:** argumentos validados, entorno mínimo y tiempo límite por herramienta.
- **Panel web:** usuarios, token, rendimiento, actividad, auditoría y actualización con vuelta atrás automática.

## 🖥 Requisitos

**Para usarlo**

- Un equipo Linux x64 o ARM de 64 bits (por ejemplo, una Raspberry Pi con sistema de 64 bits).
- Docker con Compose v2.
- Un token de bot, que da [@BotFather](https://t.me/BotFather), y tu ID de Telegram, que da [@userinfobot](https://t.me/userinfobot).

**Para construirlo desde el código**

- Lo anterior y Git. La imagen ya incluye Python 3.11 y las herramientas.

**Para ejecutarlo sin Docker**

- Linux y Python 3.11, la versión que usan la imagen y la CI. Las versiones actuales de las dependencias piden al menos Python 3.10.
- Las herramientas externas instaladas en el sistema. En Windows y macOS usa Docker: casi todas son solo para Linux.

## 📦 Guía de instalación ⚙

### Opción A: imagen publicada

No hace falta clonar el repositorio. Mira el número de la última versión en [Releases](https://github.com/FranciscoFdez05/OSINTelegramBot/releases/latest).

1. Descarga y extrae el paquete:

   ```bash
   VERSION=0.9.1
   curl -fLO "https://github.com/FranciscoFdez05/OSINTelegramBot/releases/download/v$VERSION/osintelegrambot-docker-$VERSION.tar.gz"
   tar -xzf "osintelegrambot-docker-$VERSION.tar.gz"
   cd osintelegrambot
   ```

2. Crea la configuración y pon una contraseña en `PANEL_PASSWORD`:

   ```bash
   cp .env.example .env
   nano .env
   ```

3. Arranca:

   ```bash
   docker compose up -d
   ```

4. Sigue con los [primeros pasos](#primeros-pasos).

### Opción B: clonar y construir

1. Clona el repositorio:

   ```bash
   git clone https://github.com/FranciscoFdez05/OSINTelegramBot.git
   cd OSINTelegramBot
   ```

2. Arranca con el script, sin `sudo`. Pide usuario, contraseña y puerto del panel, los guarda en `.env` y construye la imagen:

   ```bash
   ./docker-up.sh
   ```

3. Sigue con los [primeros pasos](#primeros-pasos).

También puedes usar `docker compose up -d --build`, pero entonces no podrás actualizar desde el panel.

### Opción C: sin Docker

En Debian o Ubuntu:

1. Clona el repositorio e instala las herramientas del sistema:

   ```bash
   git clone https://github.com/FranciscoFdez05/OSINTelegramBot.git
   cd OSINTelegramBot
   sudo apt install -y git nmap gobuster dirb whatweb sslscan dnsrecon curl whois dnsutils perl libnet-ssleay-perl libimage-exiftool-perl python3-venv
   ```

2. Instala nikto, que ya no está en Debian trixie, y PhoneInfoga (en ARM de 64 bits, cambia `x86_64` por `arm64`):

   ```bash
   sudo git clone https://github.com/sullo/nikto /opt/nikto
   sudo ln -s /opt/nikto/program/nikto.pl /usr/local/bin/nikto
   curl -fsSL https://github.com/sundowndev/phoneinfoga/releases/latest/download/phoneinfoga_Linux_x86_64.tar.gz | sudo tar -xz -C /usr/local/bin phoneinfoga
   ```

3. Instala theHarvester en su propio entorno. La 4.8.0 necesita Python 3.11 o posterior:

   ```bash
   sudo python3 -m venv /opt/theharvester
   sudo /opt/theharvester/bin/pip install "pycares<5" https://github.com/laramies/theHarvester/archive/refs/tags/4.8.0.tar.gz
   sudo ln -s /opt/theharvester/bin/theHarvester /usr/local/bin/theHarvester
   ```

4. Instala las dependencias de Python y arranca desde la carpeta del proyecto:

   ```bash
   python3 -m venv venv
   . venv/bin/activate
   pip install -r requirements.txt
   python main.py
   ```

### Actualizar

| Instalación | Cómo se actualiza |
|---|---|
| Imagen publicada | Extrae el `.tar.gz` nuevo sobre la misma carpeta y ejecuta, dentro de `osintelegrambot/`, `docker compose pull` y `docker compose up -d` |
| Clon con `docker-up.sh` | Botón **Actualizar** del panel (pulsa en el número de versión) o `./docker-update.sh` |

Se conservan `.env`, `config/` y `log/`. Para volver atrás con la imagen publicada, repite los pasos con el paquete anterior. En el clon, si la versión nueva no arranca bien, se vuelve sola a la anterior.

### Ver los registros y parar

```bash
docker compose logs -f
docker compose down
```

## 📋 Guía de uso 🕹

### Primeros pasos

1. Abre `http://IP_DEL_SERVIDOR:6050` y entra con el usuario y la contraseña de `.env`. Si dejaste la contraseña vacía, el bot genera una y la muestra una sola vez en `docker compose logs bot`.
2. En **Token del bot**, pega el token y pulsa **Guardar token**.
3. En **Usuarios**, escribe tu ID de Telegram y pulsa **Añadir usuario**. El primer ID será el administrador.
4. Pulsa **Reiniciar bot**.
5. Escribe `/start` al bot en Telegram.

Si lo prefieres, crea los ficheros antes de arrancar. Tienes plantillas en `config/*.example`:

```bash
echo "TU_TOKEN_DE_BOT" > config/botToken.txt
echo "TU_ID_DE_TELEGRAM" > config/usersIDs.txt
```

### Comandos

Si eliges un comando en el menú sin escribir el dato, el bot te lo pide.

| Comando | Qué hace |
|---|---|
| **Red y dominios** | |
| `/whois <dominio\|ip>` | Consulta WHOIS |
| `/dns <dominio>` | Resolución DNS |
| `/ipinfo <ip>` | Datos de una IP según ipinfo.io |
| `/nmap <ip\|host>` | Puertos y servicios (los 100 más comunes) |
| `/gobuster <url>` | Rutas web con una lista de palabras común |
| `/harvester <dominio>` | Emails y subdominios públicos |
| `/dnsrecon <dominio>` | DNS avanzado: transferencia de zona, SRV y fuerza bruta |
| `/recon <dominio>` | Informe con whois, dns, dnsrecon, whatweb y sslscan |
| **Web** | |
| `/whatweb <url>` | Tecnologías del sitio: CMS, frameworks y versiones |
| `/nikto <url>` | Vulnerabilidades web |
| `/sslscan <host>` | Configuración TLS/SSL |
| `/waf <url>` | Detección de WAF |
| **Usuarios** | |
| `/sherlock <usuario>` | Busca el usuario en redes sociales |
| `/maigret <usuario>` | Búsqueda avanzada en más de 2500 sitios |
| **Email** | |
| `/holehe <email>` | Servicios donde está registrado |
| `/h8mail <email>` | Filtraciones conocidas |
| `/emailrep <email>` | Reputación y riesgo según emailrep.io |
| **Teléfono** | |
| `/phone <+34XXXXXXXXX>` | Operador, país y tipo de línea |
| **Generales** | |
| *(foto o documento)* | Metadatos EXIF, con enlace al mapa si lleva GPS |
| `/exif` | Explica cómo enviar el archivo |
| `/history` | Tus últimas consultas, para repetirlas con un toque |
| `/cancel` | Detiene el comando en curso o en cola |
| `/start`, `/help`, `/info` | Ayuda |
| **Solo administradores** | |
| `/adduser <userID>` | Autoriza a un usuario |
| `/deluser <userID>` | Revoca a un usuario |
| `/users` | Lista los usuarios autorizados |

Para conservar los metadatos de una foto, envíala como archivo: Telegram los elimina de las imágenes comprimidas.

### Panel web

Muestra el tiempo activo, los comandos ejecutados, la tasa de éxito y el tiempo medio. Desde él se autoriza a quien haya escrito al bot, se cambia el token y se consulta la auditoría.

<p align="center">
	<img src="assets/audit.png" alt="Auditoría del panel web con filtros por comando y resultado" width="840" />
</p>

### Ajustes

En `.env`:

| Variable | Por defecto | Uso |
|---|---|---|
| `PANEL_USER` | `admin` en la plantilla | Usuario del panel. Vacío: solo se pide la contraseña |
| `PANEL_PASSWORD` | Vacía | Contraseña del panel. Vacía: se genera una. Si lleva `$`, escríbelo doble |
| `PANEL_PORT` | `6050` | Puerto. No uses `6000`: lo bloquean los navegadores |

En `config/`, que se monta como volumen y nunca va dentro de la imagen:

| Fichero | Uso |
|---|---|
| `botToken.txt` | Token del bot (solo se lee la primera línea) |
| `usersIDs.txt` | IDs autorizados, uno por línea o separados por comas. `#` inicia un comentario |
| `adminIDs.txt` | Opcional. Administradores; también deben estar en `usersIDs.txt`. Sin él, lo es el primer ID autorizado |

Si editas estos ficheros a mano, reinicia el bot. Los límites de trabajos, la caché, el bloqueo del login y el uso tras un proxy se explican en la [documentación](DOCUMENTACION.md#variables-de-entorno).

### Limitaciones

- El bot y el panel están solo en español.
- El bot puede descargar archivos de hasta 20 MB, el máximo que Telegram permite a los bots.
- El panel usa HTTP sin cifrar. Mantenlo en tu red local, no abras el puerto a internet y usa una contraseña fuerte.
- En la instalación desde el clon, el contenedor accede al socket de Docker para poder actualizarse. Eso equivale a ser root en el servidor.

### Problemas frecuentes

| Problema | Solución |
|---|---|
| El bot no responde | Tu ID no está autorizado. Aparecerá en **Usuarios** con el botón **Autorizar** |
| «No se encontró … en PATH» | Falta esa herramienta. Mira las líneas `[tools]` de `docker compose logs bot` |
| El panel dice «Demasiados intentos» | Espera 15 minutos o reinicia el contenedor |
| Olvidaste la contraseña | Cambia `PANEL_PASSWORD` en `.env` y ejecuta `docker compose up -d` (imagen publicada) o `./docker-up.sh` (clon) |
| **Actualizar** está desactivado | El panel indica el motivo. Lo habitual es no haber arrancado con `./docker-up.sh` |

### Seguridad

- Autoriza solo a quien lo necesite.
- Revisa de vez en cuando la auditoría del panel y `log/logsFile.log`.
- Mantén el bot actualizado.

### Documentación

- [Documentación completa](DOCUMENTACION.md)
- [Historial de cambios](CHANGELOG.md)

## 🤝 Contribuciones 🤝

Abre una [incidencia](https://github.com/FranciscoFdez05/OSINTelegramBot/issues) para avisar de un fallo o proponer un cambio, o envía un pull request a `main`. Antes, pasa las pruebas:

```bash
pip install "python-telegram-bot>=20.0"
python -m unittest discover -s tests -v
for f in *.sh release/*.sh; do sh -n "$f"; done
```

La CI repite estas pruebas y además construye y arranca la imagen en x64 y ARM64.

### Publicar una versión

1. Cambia `__version__` en `version.py` y añade una sección `## [X.Y.Z]` al principio de `CHANGELOG.md`.
2. Haz commit, súbelo a `main` y espera a que la CI termine bien.
3. Sube la etiqueta, con la `v` delante:

   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```

GitHub Actions sube la imagen a `ghcr.io/franciscofdez05/osintelegrambot` y crea la release en borrador. Revísala y publícala: la etiqueta `latest` se mueve entonces. El proceso completo está en la [documentación](DOCUMENTACION.md#publicación).

## 📜 Licencia

Publicado bajo la [licencia MIT](LICENSE). Las herramientas externas que ejecuta el bot son proyectos de terceros y conservan sus propias [licencias](THIRD-PARTY-NOTICES.txt).

### Aviso legal

Este software se ofrece solo con **fines educativos y personales**. Úsalo únicamente sobre sistemas propios o para los que tengas permiso explícito. El autor no se hace responsable del mal uso; cualquier modificación o alteración de datos es responsabilidad exclusiva del usuario.

---

<p align="center">Developed with ❤ by <a href="https://github.com/FranciscoFdez05">Francisco</a></p>
