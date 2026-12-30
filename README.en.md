<p align="center">
	<a href="README.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-30363D?style=for-the-badge" alt="Leer en español" /></a>
	<a href="README.en.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="English (current language)" /></a>
</p>

<h1 align="center">OSINTelegramBot</h1>

<p align="center">
	<a href="https://github.com/FranciscoFdez05/OSINTelegramBot/releases/latest"><img src="https://img.shields.io/badge/version-0.9.1-3DDC97" alt="Version 0.9.1" /></a>
	<a href="https://github.com/FranciscoFdez05/OSINTelegramBot/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/FranciscoFdez05/OSINTelegramBot/ci.yml?branch=main&label=CI&logo=github" alt="CI status" /></a>
	<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license" /></a>
</p>

<p align="center">
	<img src="https://img.shields.io/badge/Linux-compatible-E95420" alt="Compatible with Linux" />
	<img src="https://img.shields.io/badge/architecture-x64%20%7C%20ARM64-6E7681" alt="x64 and ARM64 architectures" />
	<img src="https://img.shields.io/badge/Python-3.11-3776AB" alt="Python 3.11" />
	<img src="https://img.shields.io/badge/Docker-Compose-2496ED" alt="Docker Compose" />
	<img src="https://img.shields.io/badge/Telegram-bot-26A5E4" alt="Telegram bot" />
</p>

OSINTelegramBot is a Telegram bot that runs OSINT tools on your own server and sends the results to the chat. It is for people who look into domains, IPs, usernames, emails or phone numbers and want to do it from their phone, with access limited to the people they authorize. It includes a web panel to manage users, the bot token and activity.

> [!NOTE]
> OSINTelegramBot is an independent project. It is not an official Telegram product and is not endorsed by that company.

<p align="center">
	<img src="assets/preview.png" alt="OSINTelegramBot web panel showing performance and users" width="840" />
</p>

## ✨ Features ✨

- **Restricted access:** it only answers authorized Telegram IDs. Everyone else is ignored without a reply.
- **18 commands** for networks, websites, usernames, email and phone numbers, plus EXIF metadata from photos and documents.
- **Combined report:** `/recon` gathers whois, dns, dnsrecon, whatweb and sslscan for one domain.
- **Buttons to keep digging:** each result offers other tools for the same target. Send an email, IP, domain, URL or phone number without a command and the bot suggests which ones to use.
- **Progress and cancellation:** the message shows the elapsed time, and `/cancel` stops the process.
- **Readable results:** long messages are split, and outputs over 6000 characters arrive as a `.txt` file with a summary.
- **Queue and cache:** one job per user, a cap on heavy tools running at once, and reuse of recent queries.
- **Controlled execution:** validated arguments, a minimal environment and a time limit for each tool.
- **Web panel:** users, token, performance, activity, audit log and updates with automatic rollback.

## 🖥 Requirements

**To use it**

- A Linux machine, x64 or 64-bit ARM (for example, a Raspberry Pi with a 64-bit OS).
- Docker with Compose v2.
- A bot token from [@BotFather](https://t.me/BotFather) and your Telegram ID from [@userinfobot](https://t.me/userinfobot).

**To build it from source**

- The above, plus Git. The image already includes Python 3.11 and the tools.

**To run it without Docker**

- Linux and Python 3.11, the version used by the image and CI. Current versions of the dependencies need at least Python 3.10.
- The external tools installed on the system. On Windows and macOS use Docker: most of them are Linux-only.

## 📦 Installation guide ⚙

### Option A: published image

No need to clone the repository. Check the latest version number in [Releases](https://github.com/FranciscoFdez05/OSINTelegramBot/releases/latest).

1. Download and extract the package:

   ```bash
   VERSION=0.9.1
   curl -fLO "https://github.com/FranciscoFdez05/OSINTelegramBot/releases/download/v$VERSION/osintelegrambot-docker-$VERSION.tar.gz"
   tar -xzf "osintelegrambot-docker-$VERSION.tar.gz"
   cd osintelegrambot
   ```

2. Create the configuration and set a password in `PANEL_PASSWORD`:

   ```bash
   cp .env.example .env
   nano .env
   ```

3. Start it:

   ```bash
   docker compose up -d
   ```

4. Continue with the [first steps](#first-steps).

### Option B: clone and build

1. Clone the repository:

   ```bash
   git clone https://github.com/FranciscoFdez05/OSINTelegramBot.git
   cd OSINTelegramBot
   ```

2. Start it with the script, without `sudo`. It asks for the panel username, password and port, saves them to `.env` and builds the image:

   ```bash
   ./docker-up.sh
   ```

3. Continue with the [first steps](#first-steps).

You can also use `docker compose up -d --build`, but then you will not be able to update from the panel.

### Option C: without Docker

On Debian or Ubuntu:

1. Clone the repository and install the system tools:

   ```bash
   git clone https://github.com/FranciscoFdez05/OSINTelegramBot.git
   cd OSINTelegramBot
   sudo apt install -y git nmap gobuster dirb whatweb sslscan dnsrecon curl whois dnsutils perl libnet-ssleay-perl libimage-exiftool-perl python3-venv
   ```

2. Install nikto, which is no longer in Debian trixie, and PhoneInfoga (on 64-bit ARM, replace `x86_64` with `arm64`):

   ```bash
   sudo git clone https://github.com/sullo/nikto /opt/nikto
   sudo ln -s /opt/nikto/program/nikto.pl /usr/local/bin/nikto
   curl -fsSL https://github.com/sundowndev/phoneinfoga/releases/latest/download/phoneinfoga_Linux_x86_64.tar.gz | sudo tar -xz -C /usr/local/bin phoneinfoga
   ```

3. Install theHarvester in its own environment. Version 4.8.0 needs Python 3.11 or later:

   ```bash
   sudo python3 -m venv /opt/theharvester
   sudo /opt/theharvester/bin/pip install "pycares<5" https://github.com/laramies/theHarvester/archive/refs/tags/4.8.0.tar.gz
   sudo ln -s /opt/theharvester/bin/theHarvester /usr/local/bin/theHarvester
   ```

4. Install the Python dependencies and start it from the project folder:

   ```bash
   python3 -m venv venv
   . venv/bin/activate
   pip install -r requirements.txt
   python main.py
   ```

### Updating

| Installation | How to update |
|---|---|
| Published image | Extract the new `.tar.gz` over the same folder and, inside `osintelegrambot/`, run `docker compose pull` and `docker compose up -d` |
| Clone with `docker-up.sh` | **Actualizar** button in the panel (click the version number) or `./docker-update.sh` |

Your `.env`, `config/` and `log/` are kept. To go back with the published image, repeat the steps with the previous package. With the clone, if the new version does not start properly, it returns to the previous one by itself.

### Viewing logs and stopping

```bash
docker compose logs -f
docker compose down
```

## 📋 User guide 🕹

### First steps

1. Open `http://SERVER_IP:6050` and log in with the username and password from `.env`. If you left the password empty, the bot generates one and shows it only once in `docker compose logs bot`.
2. Under **Token del bot**, paste the token and click **Guardar token**.
3. Under **Usuarios**, enter your Telegram ID and click **Añadir usuario**. The first ID becomes the administrator.
4. Click **Reiniciar bot**.
5. Send `/start` to the bot on Telegram.

If you prefer, create the files before starting. There are templates in `config/*.example`:

```bash
echo "YOUR_BOT_TOKEN" > config/botToken.txt
echo "YOUR_TELEGRAM_ID" > config/usersIDs.txt
```

### Commands

If you pick a command from the menu without typing the target, the bot asks for it.

| Command | What it does |
|---|---|
| **Network and domains** | |
| `/whois <domain\|ip>` | WHOIS lookup |
| `/dns <domain>` | DNS resolution |
| `/ipinfo <ip>` | IP details from ipinfo.io |
| `/nmap <ip\|host>` | Ports and services (the 100 most common) |
| `/gobuster <url>` | Web paths using a common wordlist |
| `/harvester <domain>` | Public emails and subdomains |
| `/dnsrecon <domain>` | Advanced DNS: zone transfer, SRV and brute force |
| `/recon <domain>` | Report with whois, dns, dnsrecon, whatweb and sslscan |
| **Web** | |
| `/whatweb <url>` | Site technologies: CMS, frameworks and versions |
| `/nikto <url>` | Web vulnerabilities |
| `/sslscan <host>` | TLS/SSL configuration |
| `/waf <url>` | WAF detection |
| **Usernames** | |
| `/sherlock <username>` | Searches for the username on social networks |
| `/maigret <username>` | Advanced search across more than 2500 sites |
| **Email** | |
| `/holehe <email>` | Services where it is registered |
| `/h8mail <email>` | Known data breaches |
| `/emailrep <email>` | Reputation and risk from emailrep.io |
| **Phone** | |
| `/phone <+34XXXXXXXXX>` | Carrier, country and line type |
| **General** | |
| *(photo or document)* | EXIF metadata, with a map link if it has GPS data |
| `/exif` | Explains how to send the file |
| `/history` | Your latest queries, to repeat with one tap |
| `/cancel` | Stops the running or queued command |
| `/start`, `/help`, `/info` | Help |
| **Administrators only** | |
| `/adduser <userID>` | Authorizes a user |
| `/deluser <userID>` | Revokes a user |
| `/users` | Lists authorized users |

To keep a photo's metadata, send it as a file: Telegram strips it from compressed images.

### Web panel

It shows uptime, commands run, success rate and average time. From here you can authorize anyone who has written to the bot, change the token and check the audit log.

<p align="center">
	<img src="assets/audit.png" alt="Web panel audit log with command and result filters" width="840" />
</p>

### Settings

In `.env`:

| Variable | Default | Purpose |
|---|---|---|
| `PANEL_USER` | `admin` in the template | Panel username. Empty: only the password is required |
| `PANEL_PASSWORD` | Empty | Panel password. Empty: one is generated. If it contains `$`, double it |
| `PANEL_PORT` | `6050` | Port. Do not use `6000`: browsers block it |

In `config/`, which is mounted as a volume and never goes inside the image:

| File | Purpose |
|---|---|
| `botToken.txt` | Bot token (only the first line is read) |
| `usersIDs.txt` | Authorized IDs, one per line or comma-separated. `#` starts a comment |
| `adminIDs.txt` | Optional. Administrators; they must also be in `usersIDs.txt`. Without it, the first authorized ID is the administrator |

If you edit these files by hand, restart the bot. Job limits, the cache, login lockout and use behind a proxy are covered in the [documentation](DOCUMENTATION.en.md#environment-variables).

### Limitations

- The bot and the panel are only available in Spanish.
- The bot can download files of up to 20 MB, the maximum Telegram allows for bots.
- The panel uses unencrypted HTTP. Keep it on your local network, do not open the port to the internet, and use a strong password.
- When installed from the clone, the container has access to the Docker socket so it can update itself. That is equivalent to being root on the server.

### Troubleshooting

| Problem | Solution |
|---|---|
| The bot does not reply | Your ID is not authorized. It will appear under **Usuarios** with an **Autorizar** button |
| "No se encontró … en PATH" | That tool is missing. Check the `[tools]` lines in `docker compose logs bot` |
| The panel says "Demasiados intentos" | Wait 15 minutes or restart the container |
| You forgot the password | Change `PANEL_PASSWORD` in `.env` and run `docker compose up -d` (published image) or `./docker-up.sh` (clone) |
| **Actualizar** is disabled | The panel shows the reason. Usually it was not started with `./docker-up.sh` |

### Security

- Authorize only the people who need it.
- Check the panel's audit log and `log/logsFile.log` from time to time.
- Keep the bot up to date.

### Documentation

- [Full documentation](DOCUMENTATION.en.md)
- [Changelog](CHANGELOG.md)

## 🤝 Contributing 🤝

Open an [issue](https://github.com/FranciscoFdez05/OSINTelegramBot/issues) to report a bug or suggest a change, or send a pull request to `main`. Run the tests first:

```bash
pip install "python-telegram-bot>=20.0"
python -m unittest discover -s tests -v
for f in *.sh release/*.sh; do sh -n "$f"; done
```

CI repeats these tests and also builds and starts the image on x64 and ARM64.

### Publishing a release

1. Change `__version__` in `version.py` and add a `## [X.Y.Z]` section at the top of `CHANGELOG.md`.
2. Commit, push to `main` and wait for CI to pass.
3. Push the tag, with the leading `v`:

   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```

GitHub Actions pushes the image to `ghcr.io/franciscofdez05/osintelegrambot` and creates a draft release. Review it and publish it: that is when the `latest` tag moves. The full process is in the [documentation](DOCUMENTATION.en.md#publishing).

## 📜 License

Released under the [MIT license](LICENSE). The external tools the bot runs are third-party projects and keep their own [licenses](THIRD-PARTY-NOTICES.txt).

### Legal notice

This software is provided for **educational and personal use only**. Use it only on systems you own or have explicit permission to test. The author is not responsible for any misuse; any modification or alteration of data is the sole responsibility of the user.

---

<p align="center">Developed with ❤ by <a href="https://github.com/FranciscoFdez05">Francisco</a></p>
