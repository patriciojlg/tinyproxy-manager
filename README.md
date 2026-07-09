# 📱 Phone Proxy Agent

Agente Python/FastAPI para gestionar **Tinyproxy** y el **modo avión** en un teléfono Android rooteado.

Permite encender/apagar Tinyproxy, verificar su salud real (request vía proxy) y forzar el cambio de IP mediante un ciclo de modo avión, todo controlado desde una API REST local.

---

## ✨ Características

- 🔄 **Gestión de Tinyproxy** — start / stop / health check funcional
- ✈️ **Ciclo de modo avión** — fuerza renovación de IP móvil/Wi-Fi
- 🌐 **Health check real** — hace una petición HTTP real a través del proxy para verificar que funciona
- 🛡️ **Autenticación opcional** — soporte para Bearer token listo para usar (desactivado por defecto en código; ver [`app/core/security.py`](app/core/security.py))
- 📊 **Respuestas en JSON** — todas las rutas devuelven JSON estructurado
- 🐚 **Scripts auxiliares** — bash scripts para instalar, arrancar y detener el agente
- 📝 **Changelog** — registro de cambios en [`changelog/CHANGELOG.md`](changelog/CHANGELOG.md)

---

## 🗂️ Estructura del proyecto

```
proxy-agent/
├── app/
│   ├── main.py                 # Punto de entrada FastAPI
│   ├── api/
│   │   ├── routes_status.py    # GET /status
│   │   ├── routes_proxy.py     # POST /proxy/{start,stop}  +  GET /proxy/health
│   │   └── routes_device.py    # POST /device/airplane-restart
│   ├── core/
│   │   ├── settings.py         # Variables de entorno (host, puertos, token, etc.)
│   │   ├── paths.py            # Rutas del sistema de archivos
│   │   └── security.py         # Stub de autenticación Bearer (opcional)
│   ├── services/
│   │   ├── tinyproxy_service.py # Lógica de arranque/parada de Tinyproxy
│   │   ├── health_service.py   # Chequeo de salud vía proxy
│   │   └── device_service.py   # Ciclo de modo avión
│   └── utils/
│       ├── shell.py            # Wrappers para ejecutar comandos shell (con/sin root)
│       └── net.py              # Peticiones HTTP a través del proxy
├── scripts/
│   ├── install.sh              # Crea directorios runtime necesarios
│   ├── start-agent.sh          # Lee .env y arranca Uvicorn
│   ├── stop-agent.sh           # Detiene el agente
│   └── airplane.sh             # Script standalone de modo avión (referencia)
├── changelog/
│   └── CHANGELOG.md            # Historial de cambios
├── .env.example                # Template de variables de entorno
├── .gitignore                  # Exclusiones (venv, runtime, .env, logs, etc.)
├── config.json                 # Configuración estática del agente
├── requirements.txt            # Dependencias Python
└── README.md                   # Este archivo
```

---

## 📋 Requisitos

- **Android 7+** con acceso root (`su` disponible)
- **Termux** instalado
- **Python 3.11+** dentro de Termux
- Binario `tinyproxy` compilado para Android ubicado en `runtime/tinyproxy/bin/`
- Archivo de configuración `tinyproxy.conf` en `runtime/tinyproxy/conf/`

> El proyecto asume que Tinyproxy ya está compilado y funcional en el dispositivo. No se incluye el binario en este repositorio.

---

## 🚀 Instalación

1. **Clonar o copiar** el proyecto al directorio de destino:

   ```bash
   # Ejemplo en Termux
   cd /data/local/
   git clone https://github.com/TU_USUARIO/TU_REPO.git proxy-agent
   cd proxy-agent
   ```

2. **Crear el entorno virtual** e instalar dependencias:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Colocar Tinyproxy** en su lugar:

   ```bash
   mkdir -p runtime/tinyproxy/bin
   mkdir -p runtime/tinyproxy/conf
   cp /ruta/a/tu/tinyproxy runtime/tinyproxy/bin/
   cp /ruta/a/tu/tinyproxy.conf runtime/tinyproxy/conf/
   chmod +x runtime/tinyproxy/bin/tinyproxy
   ```

4. **Configurar variables de entorno** copiando el template:

   ```bash
   cp .env.example .env
   nano .env          # o vim, o cualquier editor
   ```

   Modifica al menos `AGENT_TOKEN` con un valor seguro si planeas usar autenticación.

5. **Ejecutar el instalador base**:

   ```bash
   sh scripts/install.sh
   ```

---

## 🔧 Configuración (.env)

Copia `.env.example` a `.env` y ajusta los valores:

| Variable | Descripción | Default |
|----------|-------------|---------|
| `AGENT_HOST` | IP donde escucha Uvicorn | `0.0.0.0` |
| `AGENT_PORT` | Puerto del agente | `8090` |
| `AGENT_TOKEN` | Token para autenticación Bearer (opcional) | *(vacío)* |
| `TINYPROXY_PORT` | Puerto de Tinyproxy | `8888` |
| `HEALTH_TEST_URL` | URL usada para testear el proxy | `https://api.ipify.org` |
| `HEALTH_TIMEOUT_SECONDS` | Timeout del health check | `10` |

> ⚠️ **Nunca subas el archivo `.env` al repositorio.** Ya está ignorado por `.gitignore`.

---

## ▶️ Uso

### Iniciar el agente

```bash
sh scripts/start-agent.sh
```

El script lee automáticamente `AGENT_TOKEN` (y otras variables) desde `.env` antes de arrancar.

### Detener el agente

```bash
sh scripts/stop-agent.sh
```

### Verificar que está corriendo

```bash
curl http://localhost:8090/ping
# → {"ok":true,"message":"pong"}
```

---

## 🔌 Endpoints de la API

### Autenticación (opcional)

Todos los endpoints **aceptan** (pero no exigen) el siguiente header:

```
Authorization: Bearer <TU_TOKEN>
```

La autenticación Bearer está implementada en [`app/core/security.py`](app/core/security.py) mediante `require_token()`, pero **no está activa por defecto** en ninguna ruta. Si deseas habilitarla, importa y usa la dependencia en los routers de [`app/api/`](app/api/):

```python
from app.core.security import require_token
from fastapi import Depends

@router.get("/status", dependencies=[Depends(require_token)])
def status():
    ...
```

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `GET` | `/ping` | — | Health check básico (siempre público) |
| `GET` | `/status` | Opcional | Estado del agente y Tinyproxy |
| `POST` | `/proxy/start` | Opcional | Arranca Tinyproxy |
| `POST` | `/proxy/stop` | Opcional | Detiene Tinyproxy (SIGTERM → SIGKILL) |
| `GET` | `/proxy/health` | Opcional | Chequeo real: process + request vía proxy |
| `POST` | `/device/airplane-restart` | Opcional | Ciclo de modo avión (default 10s) |

### Ejemplos de `curl`

> Reemplaza `PHONE_IP` y `<TU_TOKEN>` (si usas auth).

```bash
# ✅ Health check (no requiere token)
curl http://PHONE_IP:8090/ping

# 📊 Estado general
curl http://PHONE_IP:8090/status

# 🔛 Prender Tinyproxy
curl -X POST http://PHONE_IP:8090/proxy/start

# ⏹️ Apagar Tinyproxy
curl -X POST http://PHONE_IP:8090/proxy/stop

# 🏥 Salud real del proxy (hace request vía proxy)
curl http://PHONE_IP:8090/proxy/health

# ✈️ Ciclo de modo avión (default 10s)
curl -X POST http://PHONE_IP:8090/device/airplane-restart

# 🔐 Si tienes auth activa, añade a todas las peticiones:
#   -H "Authorization: Bearer <TU_TOKEN>"
```

### Respuesta de `/device/airplane-restart`

```json
{
  "ok": true,
  "action": "airplane_restart",
  "airplane_enabled_seconds": 10,
  "enabled_result": { ... },
  "disabled_result": { ... },
  "wlan_ip": "192.168.1.105",
  "cellular_ip": "10.45.12.88"
}
```

El servicio:
1. Ejecuta **una sola invocación** de `su` con ambos comandos (`settings` + `am broadcast`) para activar modo avión.
2. Espera los segundos definidos (`airplane_enabled_seconds`).
3. Ejecuta una sola invocación de `su` para desactivar modo avión.
4. Espera 3 segundos a que Android reconecte.
5. Lee las IPs de `wlan0` y las interfaces celulares (`rmnet_data0`, `ccinet0`, `ccmni0`, `rmnet0`, `rmnet1`).

---

## 🛡️ Seguridad

- **No expongas el agente directamente a Internet.** Úsalo a través de VPN, Tailscale o WireGuard.
- **El token Bearer es opcional.** Si no lo necesitas, deja `AGENT_TOKEN` vacío o no lo configures.
- **Nunca subas `.env`** — ya está en `.gitignore`.
- **No hay ejecución arbitraria** de comandos desde la API; solo interactúa con Tinyproxy y el modo avión a través de funciones específicas.
- **Tinyproxy** es el que expone el proxy HTTP; este agente solo lo gestiona localmente.

---

## 🐛 Troubleshooting

### `Method Not Allowed` al llamar `/device/airplane-restart`
Asegúrate de usar `-X POST` (con guion):

```bash
curl -s -X POST http://PHONE_IP:8090/device/airplane-restart
```

### El agente no arranca
- Verifica que `venv` esté activado o que el script `start-agent.sh` lo active automáticamente.
- Revisa que `.env` exista y tenga `AGENT_TOKEN` definido (aunque sea un placeholder).

### Tinyproxy no arranca
- Confirma que el binario existe en `runtime/tinyproxy/bin/tinyproxy`.
- Confirma que `runtime/tinyproxy/conf/tinyproxy.conf` existe.
- Revisa los logs en `runtime/tinyproxy/logs/`.

### Error de root / `su` no encontrado
Todos los comandos que requieren root (`airplane-restart`) fallan si `su` no está disponible en el PATH de Termux. Usa Magisk o SuperSU con acceso a Termux.

---

## 📄 Changelog

Consulta [`changelog/CHANGELOG.md`](changelog/CHANGELOG.md) para ver el historial completo de versiones.

---

## 📝 Licencia

MIT
