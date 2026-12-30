# OSINTelegramBot documentation

[Español](DOCUMENTACION.md) · [Back to the README](README.en.md)

How version 0.9.1 works, how to configure it and how to develop it. To install it and get started, follow the [README](README.en.md).

## Contents

- [Architecture](#architecture)
- [Folder structure](#folder-structure)
- [How the bot works](#how-the-bot-works)
- [Tools](#tools)
- [Web panel](#web-panel)
- [Configuration](#configuration)
- [Data formats](#data-formats)
- [Panel API](#panel-api)
- [Docker](#docker)
- [Updating](#updating)
- [Tests](#tests)
- [Publishing](#publishing)

## Architecture

Everything runs in a single Python process:

- **Bot:** `main.py` receives messages by polling with `python-telegram-bot`. It needs no open ports for Telegram.
- **Tools:** each command launches an external program in another thread, so other users are not blocked.
- **Panel:** an HTTP server from the standard library, in its own thread. It uses functions passed in by `main.py` to read and change users and the token.

The panel starts before the bot. If the token is missing, the process waits for it to be set in the panel. If the panel is also disabled, it exits with code 1.

## Folder structure

| Path | Contents |
|---|---|
| `main.py` | Bot, permissions, queue, cache, history and startup |
| `version.py` | Version number, the single source |
| `utilitis/` | One module per tool |
| `utilitis/common.py` | Validation, time limits and process execution |
| `webpanel/server.py` | Panel server and API |
| `webpanel/index.html` | Panel interface |
| `webpanel/audit.py` | Audit log |
| `webpanel/stats.py` | Statistics |
| `webpanel/updater.py` | Updates from the panel |
| `config/` | Credentials and statistics. Only the examples are versioned |
| `log/` | Logs and the `logEvent.py` module |
| `tests/` | Tests |
| `release/` | Package for installing without cloning, and image test |
| `.github/workflows/` | CI and publishing |

## How the bot works

### Permissions

A first filter checks every message. If the ID is not in `usersIDs.txt`, the bot does not reply: it only records the contact, which appears in the panel so it can be authorized.

Administrators are the IDs in `adminIDs.txt` or, if it is missing or empty, the first one in `usersIDs.txt`. The list is worked out at startup. An administrator must also be in `usersIDs.txt`, because the first filter only checks that list. Administrators cannot be removed with `/deluser` or from the panel: edit the files and restart.

`/adduser`, `/deluser` and the panel write to `usersIDs.txt`, so changes are kept when the container is recreated. They also update that user's Telegram command menu.

### Life of a command

1. If the argument is missing, the bot asks for it and waits for the next message.
2. If the user already has a command running, the new one is rejected.
3. If it is a heavy tool and there are no free slots, it waits in a queue.
4. If the same query is cached, the cached result is sent.
5. The argument is validated and the tool runs. The progress message is updated every 5 seconds.
6. The result is saved to the statistics and the audit log, and sent.

`/cancel` kills the process and its children, or removes the command from the queue.

### Sending results

| Output size | Format |
|---|---|
| Fits in one message (3800 characters, including the header) | Replaces the progress message |
| Up to 6000 characters | Several numbered messages |
| Over 6000 characters | Summary with the first 15 lines and a `.txt` file |

Terminal color codes and the ads printed by some tools are removed first. Output is cut at 1 MB, or 5 MB for sherlock and maigret.

### Suggestions by target type

| Type | Buttons |
|---|---|
| Domain | whois, dns, whatweb, sslscan, harvester, recon |
| IP | whois, ipinfo, nmap |
| Email | holehe, h8mail, emailrep |
| Phone | phone |
| URL | whatweb, waf, sslscan, nikto, gobuster |

Telegram limits button data to 64 bytes, so buttons do not appear for very long targets.

### History and cache

- `/history` shows the user's last 8 distinct queries, read from the audit log.
- The cache keeps up to 200 successful results (code 0) in memory, shared by all users. It is emptied on restart.

### EXIF metadata

The bot downloads the file to a temporary folder, analyzes it with exiftool and deletes it. Details of the temporary file are left out. If there are GPS coordinates, it adds a Google Maps link.

## Tools

| Command | Program and options | Time limit | Heavy |
|---|---|---|---|
| `/whois` | `whois` | 20 s | No |
| `/dns` | `dig +nocmd +noall +answer` | 15 s | No |
| `/ipinfo` | `curl` to ipinfo.io | 12 s | No |
| `/nmap` | `nmap -Pn -T4 --top-ports 100 -sV --version-light` | 180 s | Yes |
| `/gobuster` | `gobuster dir -t 20 --timeout 10s` | 180 s | Yes |
| `/harvester` | `theHarvester -b bing,duckduckgo,baidu,hackertarget,crtsh -l 200` | 120 s | Yes |
| `/dnsrecon` | `dnsrecon -t std,brt,srv,axfr` | 90 s | Yes |
| `/recon` | whois, dns, dnsrecon, whatweb and sslscan, one after another | Each tool's own | Yes |
| `/whatweb` | `whatweb --color=never -a 3` | 30 s | No |
| `/nikto` | `nikto -nointeractive -maxtime 90s` | 120 s | Yes |
| `/sslscan` | `sslscan --no-colour` | 30 s | No |
| `/waf` | `wafw00f` | 30 s | No |
| `/sherlock` | `sherlock --timeout 10 --print-found` | 180 s | Yes |
| `/maigret` | `maigret --no-color --timeout 10` | 300 s | Yes |
| `/holehe` | `holehe` | 120 s | Yes |
| `/h8mail` | `h8mail -t` | 60 s | Yes |
| `/emailrep` | `curl` to emailrep.io | 15 s | No |
| `/phone` | `phoneinfoga scan -n` | 30 s | No |
| EXIF | `exiftool -a -u -G1` | 30 s | No |

Time limits are set in `utilitis/common.py`. `/gobuster` uses the first wordlist it finds; in the image, `/usr/share/dirb/wordlists/common.txt`.

theHarvester is installed from GitHub into `/opt/theharvester`, its own environment, because its dependencies clash with those of other tools. It uses 4.8.0, the last version that supports Python 3.11, with `pycares` older than 5. Change the version with `THEHARVESTER_VERSION` in the `Dockerfile`.

### Validation and execution

- Only one argument is accepted, and it cannot start with `-`.
- Domains, IPs, URLs, emails, usernames and phone numbers each have their own validator. Phone numbers use the international format. IP ranges are not allowed.
- URLs must be `http` or `https`, with no username or password. If the protocol is missing, `http://` is added.
- Programs are launched without a shell and only receive the `PATH` and `LC_ALL` variables.

| Code | Meaning |
|---|---|
| `0` | Success |
| `124` | Timed out. Any output so far is sent |
| `130` | Cancelled |
| Other | Whatever the tool returns |

### Adding a tool

1. Create `utilitis/NAME.py` with `nombre`, `usage` and a `run(args)` function that returns the output and the code. Use the validators and `ejecutar` from `common.py`.
2. Set its time limit in `timeouts`, in `common.py`.
3. In `main.py`, add it to `commandHandlers`, `menuComandos` and the `/start` text. If it is heavy, add it to `comandosPesados` too.
4. Add the program to the `Dockerfile` or `requirements.txt`, and to `docker-entrypoint.sh`.

## Web panel

| Section | Contents |
|---|---|
| **Rendimiento** | Uptime, runs, success and average time, overall and per command |
| **Usuarios** | Authorized users and contacts without access, with buttons to authorize or remove |
| **Token del bot** | Masked token and a form to change it |
| **Actividad reciente** | The last 50 contacts and commands |
| **Auditoría** | The last 500 events, with search and filters |

It refreshes every 10 seconds. A new token takes effect when you click **Reiniciar bot**.

### Password

It is looked up in this order:

1. The `PANEL_PASSWORD` variable.
2. The `config/panelPassword.txt` file.
3. If there is none, one is generated, shown once in the console, and its hash is saved to that file.

The file only stores a PBKDF2-SHA256 hash with 600,000 iterations. To change the password, write the new one in plain text and restart: it is converted automatically.

### Protection

- After several failures within 15 minutes, the IP is blocked for a while.
- Sessions last 8 hours and are lost on restart. The cookie is `HttpOnly` and `SameSite=Strict`.
- POST requests require the `X-Panel: 1` header, which a form on another site cannot send.
- If you use a reverse proxy with HTTPS, enable `PANEL_TRUST_PROXY` and have it send `X-Forwarded-Proto: https`, so the cookie gets `Secure`. Only enable it if the panel cannot be reached without going through the proxy: the IP comes from a header that a direct client could forge.

## Configuration

### Files

| File | Purpose |
|---|---|
| `config/botToken.txt` | Bot token. Only the first line is read |
| `config/usersIDs.txt` | Authorized IDs, one per line or comma-separated. `#` at the start of a line makes it a comment |
| `config/adminIDs.txt` | Optional. Administrator IDs, in the same format |
| `config/panelPassword.txt` | Hash of the panel password, if `PANEL_PASSWORD` is not used |
| `config/stats.json` | Statistics. Created by the bot |

### Environment variables

| Variable | Default | Purpose | Read from `.env` |
|---|---|---|---|
| `PANEL_USER` | Empty | Panel username. Empty: password only | Yes |
| `PANEL_PASSWORD` | Empty | Panel password | Yes |
| `PANEL_PORT` | `6050` | Panel port | Yes |
| `PANEL_HOST` | `0.0.0.0` | Address it listens on | No |
| `PANEL_ENABLED` | `1` | `0` disables the panel | No |
| `PANEL_MAX_FAILS` | `5` | Failed logins before the IP is blocked | No |
| `PANEL_LOCKOUT` | `900` | Lockout in seconds | No |
| `PANEL_TRUST_PROXY` | `0` | `1` takes the client IP from `X-Forwarded-For` | No |
| `PANEL_COOKIE_SECURE` | `auto` | `1` always marks the cookie as `Secure`, `0` never, `auto` depends on `X-Forwarded-Proto` | No |
| `MAX_HEAVY_JOBS` | `3` | Heavy tools running at once | No |
| `CACHE_TTL` | `300` | Seconds a result is reused. `0` disables the cache | No |
| `CONFIG_DIR` | `config` | Configuration folder. In Docker, `/app/config` | No |
| `UPDATE_BRANCH` | `main` | Branch checked for the latest version | No |

The Compose files only pass the variables marked "Yes" to the container. To change the others, create `docker-compose.override.yml` next to `docker-compose.yml`. Compose applies it automatically, and it is kept when you update:

```yaml
services:
  bot:
    environment:
      - MAX_HEAVY_JOBS=2
      - CACHE_TTL=600
```

Apply the change with `docker compose up -d` if you use the published image, or `./docker-up.sh` if you use the clone.

If you disable the panel in Docker, the container will show as `unhealthy`, because the health check queries the panel. `docker-update.sh` would treat that as a failure and return to the previous version.

`PROJECT_DIR`, `PUID`, `PGID`, `BOT_VERSION`, `BOT_IMAGE` and `INSTALL_MODE` are handled by the scripts and Compose. The container's time zone is `Europe/Madrid`.

## Data formats

### `log/audit.jsonl`

One JSON object per line. It records tool runs, EXIF analyses, administration commands and unauthorized contacts:

```json
{"t": 1767100000, "user": 123456789, "username": "ejemplo", "cmd": "whois", "args": ["example.com"], "result": "ok", "exit": 0, "seconds": 1.42}
```

| Field | Contents |
|---|---|
| `t` | Date in Unix seconds |
| `user`, `username` | Telegram ID and username |
| `cmd`, `args` | Command and up to 10 arguments |
| `result` | `ok`, `error`, `cancelado` (cancelled), `ignorado` (not authorized) or `denegado` (not an administrator) |
| `exit`, `seconds` | Code and duration, if any. The duration is 0 if it came from the cache |

Above 5 MB it becomes `audit.jsonl.1`, which replaces the previous one.

### Other files

| File | Contents |
|---|---|
| `config/stats.json` | `users` and `commands` objects, and the `recent` list |
| `log/logsFile.log` | Text log: `DATE \| message`. It is not rotated |
| `log/update.log` | Output of the last update started from the panel |

## Panel API

It uses JSON. Except for `/`, `/api/health` and `/api/login`, everything requires the `sid` session cookie. POST requests must include `X-Panel: 1`, and up to 4096 bytes of their body are read.

| Method and path | Body | Purpose |
|---|---|---|
| `GET /` | | Panel page |
| `GET /api/health` | | Status and version |
| `GET /api/state` | | Users, masked token, performance and audit log |
| `GET /api/update` | | Installed version, latest version and update status. `?force=1` ignores the 10-minute cache |
| `POST /api/login` | `user`, `password` | Logs in |
| `POST /api/logout` | | Logs out |
| `POST /api/users/add` | `id` | Authorizes a user |
| `POST /api/users/del` | `id` | Removes a user who is not an administrator |
| `POST /api/token` | `token` | Saves the token |
| `POST /api/restart` | | Restarts the bot |
| `POST /api/update/start` | | Starts the update |

Errors return `{"error": "message"}`:

| Code | Reason |
|---|---|
| `400` | Invalid data |
| `401` | No session or wrong credentials |
| `403` | `X-Panel` is missing |
| `404` | Path does not exist |
| `409` | Cannot update |
| `429` | IP blocked. `Retry-After` gives the seconds |

```bash
curl http://localhost:6050/api/health
```

```json
{"ok": true, "version": "0.9.1"}
```

## Docker

The image is based on `python:3.11-slim`. If a system tool cannot be installed, the build continues and `docker-entrypoint.sh` tries again on every start. Tools that are still missing are reported in the log and the bot starts anyway.

| | Published image | Clone |
|---|---|---|
| Compose file | `release/docker-compose.yml` | `docker-compose.yml` |
| Image | `ghcr.io/franciscofdez05/osintelegrambot` | `osintelegrambot`, built on the server |
| Volumes | `config/` and `log/` | The same, plus the project folder and the Docker socket |
| Update from the panel | No | Yes, with `docker-up.sh` |

The health check queries `/api/health` every 5 seconds. The token, the IDs and `.env` are excluded from the image.

To build by hand with the latest Python base image:

```bash
docker compose build --pull
```

## Updating

### From the clone

`docker-update.sh` runs without `sudo` and needs `.env`, which `docker-up.sh` creates:

1. It stops if there are local changes in versioned files.
2. It downloads the changes with `git pull --ff-only`.
3. It builds the image tagged with the new version.
4. It recreates the container and waits up to 90 seconds for it to be healthy.
5. If that fails, it returns to the previous version's image. The code stays updated, and the script explains how to undo that.

`./docker-update.sh --sin-pull` rebuilds without downloading anything. Rolling back requires the previous version to have its own tagged image: it does not help if only the code changes and the version number stays the same.

The **Actualizar** button runs the same script in a helper container, `osintelegrambot-updater`, because the bot's own container is recreated during the process.

### From the published image

Each `.tar.gz` package pins its image version. Extract the new one on top and run:

```bash
docker compose pull
docker compose up -d
```

## Tests

```bash
pip install "python-telegram-bot>=20.0"
python -m unittest discover -s tests -v
for f in *.sh release/*.sh; do sh -n "$f"; done
```

They cover the version and changelog, the validators, execution with a time limit, panel access, the updater and user management. They do not touch the real configuration or logs. The execution test is skipped on Windows.

CI runs on every push to `main` and on every pull request. It also builds the image on x64 and ARM64 and tests it with:

```bash
sh release/probar-imagen.sh VERSION IMAGE
```

The script checks that the image contains no secrets and that theHarvester starts, creates the package, starts it and verifies its health and version. It uses the container name `osintelegrambot` and port 6050, so do not run it where the bot is already running.

## Publishing

When a `vX.Y.Z` tag is pushed, `release.yml`:

1. Checks that the tag matches `version.py` and that the changelog has that section. If not, it stops.
2. Runs the full CI.
3. Builds, tests and pushes the image for each architecture.
4. Joins them under the `X.Y.Z` tag of `ghcr.io/franciscofdez05/osintelegrambot`.
5. Creates a draft release with the changelog notes, the `.tar.gz` and `SHA256SUMS`.

Review the draft and publish it. `docker-latest.yml` then moves `latest` to that version, if it is the most recent one.

You can also create the release from the GitHub website with a new tag. Mark it as a pre-release: the process completes it and, once everything passes, you remove the mark yourself.

To create only the package, in `dist/`:

```bash
sh release/empaquetar.sh 0.9.1 ghcr.io/franciscofdez05/osintelegrambot
```
