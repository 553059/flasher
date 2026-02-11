import subprocess
import shutil
import logging
from typing import Tuple, Optional, List

logger = logging.getLogger(__name__)


def setup_logging(level: str = "INFO"):
    """Configura el logging del proyecto con un formato consistente."""
    numeric = getattr(logging, level.upper(), logging.INFO)
    root = logging.getLogger()
    if not root.handlers:
        handler = logging.StreamHandler()
        fmt = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        root.addHandler(handler)
    root.setLevel(numeric)
    logger.debug("Logging configured. level=%s", level)


def run_cmd(cmd: List[str], timeout: int = 30) -> Tuple[int, str, str]:
    """Ejecuta un comando y devuelve (code, stdout, stderr)."""
    logger.debug("Ejecutando cmd: %s", cmd)
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
        logger.debug("Cmd result code=%s stdout=%s stderr=%s", p.returncode, (p.stdout or '')[:200], (p.stderr or '')[:200])
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except subprocess.TimeoutExpired:
        logger.error("Timeout al ejecutar: %s", cmd)
        return -1, "", "timeout"


def binary_exists(name: str) -> bool:
    exists = shutil.which(name) is not None
    logger.debug("binary_exists(%s) -> %s", name, exists)
    return exists


def safe_print(s: str):
    print(s)
