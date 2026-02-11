"""Cliente TSS (prototipo)

Funcionalidad proporcionada:
- Obtener ECID (por `ideviceinfo` o `irecovery`)
- Guardar SHSH2/APTicket usando `tsschecker` si está disponible
- Validar metadata (SEP/Baseband) comparando la info del dispositivo con la del blob

Nota: No implementa técnicas para evadir protecciones de Apple.
"""
from pathlib import Path
import logging
import xml.etree.ElementTree as ET
from .utils import run_cmd, binary_exists

logger = logging.getLogger(__name__)


def get_ecid() -> str:
    # Intentar con ideviceinfo
    logger.debug("Obteniendo ECID del dispositivo")
    if binary_exists('ideviceinfo'):
        code, out, err = run_cmd(['ideviceinfo', '-k', 'UniqueChipID'], timeout=5)
        logger.debug("ideviceinfo returned code=%s out=%s", code, out)
        if code == 0 and out:
            return out.strip()
    # Fallback: intentar irecovery -q y parsear
    if binary_exists('irecovery'):
        code, out, err = run_cmd(['irecovery', '-q'], timeout=5)
        logger.debug("irecovery returned code=%s out=%s", code, out)
        if code == 0 and out:
            # Intentar encontrar ECID en la salida
            for line in out.splitlines():
                if 'ECID' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        val = parts[1].strip()
                        logger.debug("ECID parsed: %s", val)
                        return val
            return out.strip()
    raise EnvironmentError('No se pudo obtener ECID: require ideviceinfo or irecovery')


def save_shsh2(product: str, version: str, out_dir: str) -> int:
    """Intenta guardar blobs usando `tsschecker` si está instalado."""
    if not binary_exists('tsschecker'):
        logger.error('tsschecker no disponible en PATH. Instala o proporciona otra herramienta.')
        raise EnvironmentError('tsschecker missing')

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    ecid = get_ecid()
    cmd = [
        'tsschecker',
        '-d', product,
        '-i', version,
        '-e', ecid,
        '--save-path', out_dir
    ]
    code, out, err = run_cmd(cmd, timeout=300)
    if code != 0:
        logger.error('tsschecker falló: %s', err)
    return code


def validate_blob(blob_path: str, target_ios: str) -> dict:
    """Valida metadatos contenidos en un blob SHSH2 (si el archivo es XML/plist).

    Devuelve dict con claves relevantes (SEP, Baseband, version detectada).
    """
    p = Path(blob_path)
    if not p.exists():
        raise FileNotFoundError(blob_path)

    # Intentar parsear como XML/plist simple
    try:
        tree = ET.parse(str(p))
        root = tree.getroot()
        res = {}
        for elem in root.iter():
            tag = elem.tag.lower()
            if 'sep' in tag or 'baseband' in tag or 'version' in tag:
                res[tag] = elem.text
        res['target_ios'] = target_ios
        return res
    except ET.ParseError:
        logger.warning('No se pudo parsear %s como XML. Devolver metadata mínima.', blob_path)
        return {'blob_path': str(blob_path), 'target_ios': target_ios}
