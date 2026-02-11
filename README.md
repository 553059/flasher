# Flasher (prototipo)

[![CI](https://github.com/<OWNER>/<REPO>/actions/workflows/ci.yml/badge.svg)](https://github.com/<OWNER>/<REPO>/actions/workflows/ci.yml) [![Codecov](https://codecov.io/gh/<OWNER>/<REPO>/branch/main/graph/badge.svg?token=<CODECOV_TOKEN>)](https://codecov.io/gh/<OWNER>/<REPO>)

Herramienta en Python para interactuar con iPhones en **Modo Recovery**, con soporte para: escaneo de dispositivos, flasheo con `idevicerestore`, extracción de diagnósticos y guardado/validación de SHSH2 (APTicket) mediante TSS (cuando esté disponible).

Prerequisitos
- Python 3.8+
- Binarios de libimobiledevice instalados y disponibles en PATH: `irecovery`, `ideviceinfo`, `idevicerestore`, etc.
- (Opcional) `pymobiledevice3` para interacción nativa en Python.
- (Opcional) `tsschecker` o herramientas equivalentes para guardar SHSH2/APTicket.

Instalación
```
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Uso básico
- Escanear: `python -m flasher.cli scan`
- Flashear: `python -m flasher.cli flash --ipsw path/to/file.ipsw --yes`
- Extraer diagnósticos: `python -m flasher.cli dump-diagnostics`
- Guardar blobs: `python -m flasher.cli tss save-blobs --out blobs/`

Limitaciones y ética
- Esta herramienta **no** implementa ni ayuda a evadir protecciones de Apple (SEP, bypass, etc.). Sólo guarda metadata y blobs cuando el servidor TSS los firma y los comandos para backup/flasheo usan utilidades públicas.

Contribuciones
- Abre un issue para reportar bugs o sugerir mejoras.

Licencia
- MIT
