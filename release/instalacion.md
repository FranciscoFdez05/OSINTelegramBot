
### Instalación
- **Paquete para Docker** (Linux x64 o ARM de 64 bits, sin clonar el repositorio): descarga `osintelegrambot-docker-__VERSION__.tar.gz`, extráelo, copia `.env.example` como `.env`, pon una contraseña en `PANEL_PASSWORD` y ejecuta `docker compose up -d`. Puedes comprobar la descarga con `SHA256SUMS`.
- **Para actualizar:** extrae el paquete sobre la carpeta que ya tienes y ejecuta `docker compose pull` y `docker compose up -d`. Se conservan `.env`, `config/` y `log/`.
- **Solo la imagen:** `docker pull __IMAGEN__:__VERSION__`.
