"""Extractor de backup / utilidades relacionadas.

En recovery la extracción es limitada; este módulo ofrece wrappers para `idevicebackup2`
cuando sea posible y funciones informativas para el usuario.
"""
from pathlib import Path
import logging
from .utils import run_cmd, binary_exists

logger = logging.getLogger(__name__)


def backup_list() -> str:
    if not binary_exists('idevicebackup2'):
        raise EnvironmentError('idevicebackup2 not found')
    code, out, err = run_cmd(['idevicebackup2', 'list'], timeout=30)
    if code != 0:
        logger.error('idevicebackup2 list falló: %s', err)
    return out


def extract_item(item: str, dest: str) -> int:
    if not binary_exists('idevicebackup2'):
        raise EnvironmentError('idevicebackup2 not found')
    code, out, err = run_cmd(['idevicebackup2', 'pull', item, dest], timeout=120)
    if code != 0:
        logger.error('idevicebackup2 pull falló: %s', err)
    return code
