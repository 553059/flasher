"""Módulo para detectar dispositivos en modo recovery y obtener información básica.

Estrategia:
- Preferir `pymobiledevice3` si está disponible.
- Si no, usar binarios: `irecovery` y `ideviceinfo`.

Esta implementación es de prototipo y hace un "best-effort" para obtener UDID/model/version.
"""

from typing import List, Dict, Optional
import logging
from .utils import run_cmd, binary_exists

logger = logging.getLogger(__name__)


def _try_pymobiledevice3_scan() -> Optional[List[Dict[str, str]]]:
    try:
        import pymobiledevice3 as pm
    except Exception:
        return None

    devices = []
    try:
        # API puede variar; intentamos obtener lista de dispositivos
        devs = pm.get_usb_devices()
        for d in devs:
            devices.append({
                "udid": getattr(d, 'udid', str(d)),
                "product": getattr(d, 'product', 'unknown'),
                "mode": 'recovery' if getattr(d, 'recovery', False) else 'normal',
            })
        return devices
    except Exception as e:
        logger.debug("pymobiledevice3 scan falló: %s", e)
        return None


def _cmd_scan() -> List[Dict[str, str]]:
    results = []

    logger.debug("Realizando scan por binarios (irecovery/ideviceinfo)")

    # 1) Preguntar a irecovery
    if binary_exists("irecovery"):
        code, out, err = run_cmd(["irecovery", "-q"], timeout=5)
        logger.debug("irecovery salida code=%s", code)
        if code == 0 and out:
            # Formato variable; sólo devolver salida cruda como fallback
            results.append({"raw": out})

    # 2) Intentar ideviceinfo si está disponible (puede funcionar en modo normal)
    if binary_exists("ideviceinfo"):
        code, out, err = run_cmd(["ideviceinfo"], timeout=3)
        logger.debug("ideviceinfo salida code=%s", code)
        if code == 0 and out:
            # Extraer clave básica si es posible
            info = {}
            for line in out.splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    info[k.strip()] = v.strip()
            results.append(info)

    return results


def scan() -> List[Dict[str, str]]:
    """Detecta dispositivos en modo recovery o conectados.

    Devuelve una lista de diccionarios con metadatos encontrados.
    """
    logger.info("Iniciando scan de dispositivos")
    res = _try_pymobiledevice3_scan()
    if res:
        logger.info("Scan realizado con pymobiledevice3, se encontraron %d dispositivos", len(res))
        return res
    logger.info("Falling back a comandos de sistema para detectar dispositivos")
    return _cmd_scan()
