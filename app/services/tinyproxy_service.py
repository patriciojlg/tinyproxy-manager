import os
import signal
import subprocess
import time
from pathlib import Path

from app.core.paths import TINYPROXY_BIN, TINYPROXY_CONF, TINYPROXY_PID
from app.core.settings import TINYPROXY_PORT
from app.utils.shell import run_command


def _read_pid() -> int | None:
    try:
        if not TINYPROXY_PID.exists():
            return None
        raw_pid = TINYPROXY_PID.read_text().strip()
        if not raw_pid:
            return None
        return int(raw_pid)
    except Exception:
        return None


def _is_pid_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def is_tinyproxy_running() -> bool:
    pid = _read_pid()
    if pid and _is_pid_running(pid):
        return True
    # Fallback por si el pidfile falló
    result = run_command(["pidof", "tinyproxy"], timeout=3)
    return result["ok"] and bool(result["stdout"])


def get_tinyproxy_status() -> dict:
    pid = _read_pid()
    running = False
    if pid:
        running = _is_pid_running(pid)
    if not running:
        fallback = run_command(["pidof", "tinyproxy"], timeout=3)
        if fallback["ok"] and fallback["stdout"]:
            try:
                pid = int(fallback["stdout"].split()[0])
                running = True
            except Exception:
                pass
    return {
        "running": running,
        "status": "running" if running else "stopped",
        "pid": pid if running else None,
        "port": TINYPROXY_PORT,
    }


def start_tinyproxy() -> dict:
    current = get_tinyproxy_status()
    if current["running"]:
        return {
            "ok": True,
            "action": "start",
            "status": "already_running",
            "tinyproxy": current,
        }

    if not Path(TINYPROXY_BIN).exists():
        return {
            "ok": False,
            "action": "start",
            "error": f"Tinyproxy binary not found: {TINYPROXY_BIN}",
        }

    if not Path(TINYPROXY_CONF).exists():
        return {
            "ok": False,
            "action": "start",
            "error": f"Tinyproxy config not found: {TINYPROXY_CONF}",
        }

    try:
        process = subprocess.Popen(
            [str(TINYPROXY_BIN), "-c", str(TINYPROXY_CONF)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        TINYPROXY_PID.parent.mkdir(parents=True, exist_ok=True)
        TINYPROXY_PID.write_text(str(process.pid))

        time.sleep(0.3)
        status = get_tinyproxy_status()

        return {
            "ok": status["running"],
            "action": "start",
            "status": status["status"],
            "tinyproxy": status,
        }
    except Exception as e:
        return {
            "ok": False,
            "action": "start",
            "error": str(e),
        }


def stop_tinyproxy() -> dict:
    status = get_tinyproxy_status()
    if not status["running"] or not status["pid"]:
        return {
            "ok": True,
            "action": "stop",
            "status": "already_stopped",
            "tinyproxy": status,
        }

    pid = status["pid"]
    try:
        os.kill(pid, signal.SIGTERM)
        for _ in range(10):
            if not _is_pid_running(pid):
                break
            time.sleep(0.2)
        if _is_pid_running(pid):
            os.kill(pid, signal.SIGKILL)
        try:
            TINYPROXY_PID.unlink(missing_ok=True)
        except Exception:
            pass
        new_status = get_tinyproxy_status()
        return {
            "ok": not new_status["running"],
            "action": "stop",
            "status": new_status["status"],
            "tinyproxy": new_status,
        }
    except Exception as e:
        return {
            "ok": False,
            "action": "stop",
            "error": str(e),
        }
