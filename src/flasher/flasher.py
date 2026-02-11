"""Wrappers para flasheo usando idevicerestore.

Nota: idevicerestore debe estar instalado y en PATH. Esta función actúa como wrapper seguro:
 - Valida que el archivo IPSW existe.
 - Requiere confirmación explícita `--yes` para ejecución no interactiva.
"""
from pathlib import Path
import logging
from .utils import run_cmd, binary_exists

logger = logging.getLogger(__name__)


def flash_ipsw(ipsw_path: str, yes: bool = False, extra_args: list = None) -> int:
    p = Path(ipsw_path)
    logger.debug("Intentando flashear IPSW: %s", ipsw_path)
    if not p.exists():
        logger.error("El archivo IPSW no existe: %s", ipsw_path)
        raise FileNotFoundError(ipsw_path)

    if not binary_exists("idevicerestore"):
        logger.error("idevicerestore no encontrado en PATH. Instala libimobiledevice/idevicerestore.")
        raise EnvironmentError("idevicerestore missing")

    cmd = ["idevicerestore"]
    if extra_args:
        cmd.extend(extra_args)
    cmd.append(str(p))

    if not yes:
        confirm = input(f"Ejecutar: {' '.join(cmd)} ? [y/N]: ")
        if confirm.lower() != 'y':
            logger.info("Operación abortada por el usuario.")
            return -1

    logger.info("Ejecutando: %s", ' '.join(cmd))
    logger.debug("Comando completo: %s", ' '.join(cmd))
    code, out, err = run_cmd(cmd, timeout=3600)
    if code != 0:
        logger.error("idevicerestore falló. code=%s err=%s", code, err[:500])
        logger.debug("idevicerestore stdout: %s", out[:500])
    else:
        logger.info("idevicerestore finalizó correctamente.")
        logger.debug("idevicerestore stdout: %s", out[:500])
    return code
