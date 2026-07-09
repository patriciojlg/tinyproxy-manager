import subprocess
import time

from app.utils.shell import run_root_command


def _set_airplane_mode(enabled: bool) -> dict:
    value = "1" if enabled else "0"
    state = "true" if enabled else "false"

    # Igual que airplane.sh: una sola invocación su -> sh con ambos comandos
    combined = (
        f"sh -c 'settings put global airplane_mode_on {value}; "
        f"am broadcast -a android.intent.action.AIRPLANE_MODE --ez state {state}'"
    )
    result = run_root_command(combined, timeout=5)
    return result


def _get_iface_ip(iface: str) -> str:
    try:
        result = subprocess.run(
            ["ip", "addr", "show", iface],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode != 0:
            return ""
        for line in result.stdout.splitlines():
            if "inet " in line:
                parts = line.strip().split()
                if len(parts) >= 2:
                    return parts[1].split("/")[0]
        return ""
    except Exception:
        return ""


def airplane_restart(seconds: int = 10) -> dict:
    seconds = max(3, min(seconds, 60))

    on_result = _set_airplane_mode(True)
    if not on_result["ok"]:
        return {
            "ok": False,
            "action": "airplane_restart",
            "stage": "enable_airplane_mode",
            "error": on_result,
        }

    time.sleep(seconds)

    off_result = _set_airplane_mode(False)

    # Pequeña pausa para que Android reconecte antes de leer IPs (igual que airplane.sh)
    time.sleep(3)

    wlan_ip = _get_iface_ip("wlan0")

    cellular_ip = ""
    for iface in ("rmnet_data0", "ccinet0", "ccmni0", "rmnet0", "rmnet1"):
        ip = _get_iface_ip(iface)
        if ip:
            cellular_ip = ip
            break

    return {
        "ok": off_result["ok"],
        "action": "airplane_restart",
        "airplane_enabled_seconds": seconds,
        "enabled_result": on_result,
        "disabled_result": off_result,
        "wlan_ip": wlan_ip,
        "cellular_ip": cellular_ip,
    }
