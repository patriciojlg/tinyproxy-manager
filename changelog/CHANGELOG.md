# Changelog - Phone Proxy Agent

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es/1.0.0/).

---

## [0.2.0] - 2026-07-09

### Changed
- **`app/services/device_service.py`**: refactorización completa del endpoint `/device/airplane-restart` para alinearse con el comportamiento del script `scripts/airplane.sh`.
  - **Comando `su` consolidado**: ambos comandos (`settings put global airplane_mode_on` + `am broadcast`) ahora se ejecutan en una **única invocación** de `su -c "sh -c '...; ...'"`, reduciendo overhead y potenciales condiciones de carrera.
  - **Pausa post-desactivación**: agregada espera de **3 segundos** tras desactivar el modo avión, antes de leer IPs. Permite que Android reconecte datos/Wi-Fi.
  - **Lectura de IPs**: la respuesta del endpoint ahora incluye `wlan_ip` y `cellular_ip`, obtenidas mediante `ip addr show` sobre las interfaces `wlan0`, `rmnet_data0`, `ccinet0`, `ccmni0`, `rmnet0`, `rmnet1`.
  - **Estructura de respuesta modificada**: eliminados los campos anidados `settings` y `broadcast`; reemplazados por `enabled_result` y `disabled_result` con la salida directa del comando consolidado.

### Fixed
- **Reinicio del servidor requerido**: Uvicorn no tiene hot-reload activo. Tras modificar `device_service.py` se reinició el proceso explícitamente (`pkill` + relanzamiento) para cargar la nueva lógica.

---

## [0.1.0] - 2026-07-09

### Added
- Creación inicial del proyecto **Phone Proxy Agent**.
- API REST en **FastAPI** (`app.main`) con las siguientes rutas:
  - `GET /ping` — health check simple.
  - `GET /status` — estado general del agente y Tinyproxy.
  - `POST /proxy/start` — arranca Tinyproxy con su configuración.
  - `POST /proxy/stop` — detiene Tinyproxy (SIGTERM, fallback SIGKILL).
  - `GET /proxy/health` — verifica que el proceso Tinyproxy responda correctamente vía proxy.
  - `POST /device/airplane-restart` — activa modo avión N segundos y lo desactiva (requiere root/su).
- Servicios backend:
  - `app/services/tinyproxy_service.py` — gestión de proceso Tinyproxy (PID file, pidof fallback, start/stop).
  - `app/services/health_service.py` — chequeo de salud mediante request real a través del proxy.
  - `app/services/device_service.py` — control de modo avión vía `su` + `settings` + `am broadcast`.
- Utilidades:
  - `app/utils/shell.py` — wrappers `run_command()` y `run_root_command()` para ejecutar shell desde Python.
  - `app/utils/net.py` — `request_through_proxy()` para testear conectividad real por el proxy.
- Configuración centralizada:
  - `app/core/settings.py` — variables de entorno para host, puertos, token, health check URL, timeouts.
  - `app/core/paths.py` — rutas base en `/data/local/proxy-agent/runtime/`.
  - `app/core/security.py` — stub para futura protección de endpoints.
- Scripts auxiliares en `scripts/`:
  - `install.sh` — crea estructura de directorios runtime.
  - `start-agent.sh` — levanta Uvicorn en background.
  - `stop-agent.sh` — mata proceso del agente.
  - `airplane.sh` — script bash standalone para toggle de modo avión (referencia funcional).
- Documentación:
  - `README.md` — guía de instalación, uso y endpoints.
  - `requirements.txt` — dependencias: `fastapi`, `uvicorn`, `requests`, `python-dotenv`.

### Notes
- Target: Android rooteado con Termux.
- Directorio de despliegue esperado: `/data/local/proxy-agent`.
- Tinyproxy binario y config deben copiarse manualmente a `runtime/tinyproxy/bin/` y `runtime/tinyproxy/conf/`.
