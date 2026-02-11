import click
import logging
from . import __version__
from .recovery_manager import scan
from .flasher import flash_ipsw
from .backup_extractor import backup_list, extract_item
from .tss_client import save_shsh2, validate_blob
from .utils import setup_logging

logger = logging.getLogger('flasher')


@click.group()
@click.option('--log-level', default='INFO', help='Logging level (DEBUG, INFO, WARNING, ERROR)')
@click.version_option(version=__version__)
def cli(log_level):
    """Flasher CLI (prototipo)"""
    setup_logging(log_level)
    logger.debug("CLI iniciada con log_level=%s", log_level)


@cli.command()
def scan_cmd():
    """Detectar dispositivos (modo recovery y conectados)."""
    devices = scan()
    if not devices:
        click.echo('No se detectaron dispositivos.')
        return
    for d in devices:
        click.echo('---')
        for k, v in d.items():
            click.echo(f"{k}: {v}")


@cli.command()
@click.option('--ipsw', '-i', required=True, type=click.Path(exists=True, dir_okay=False), help='Ruta al archivo .ipsw')
@click.option('--yes', '-y', is_flag=True, help='Confirmar ejecución sin preguntar')
def flash(ipsw, yes):
    """Flash de un archivo .ipsw usando idevicerestore."""
    r = flash_ipsw(ipsw, yes=yes)
    if r == 0:
        click.echo('Flasheo completado.')
    elif r == -1:
        click.echo('Operación abortada por el usuario.')
    else:
        click.echo('Flasheo falló. Revisa los logs.')


@cli.command()
def dump_diagnostics():
    """Intentar extraer diagnósticos mientras el dispositivo está en recovery."""
    # En este prototipo hacemos un intento con irecovery si está presente
    import subprocess
    from .utils import binary_exists, run_cmd

    if not binary_exists('irecovery'):
        click.echo('irecovery no disponible en PATH. No se pueden extraer diagnósticos.')
        return
    click.echo('Intentando obtener logs con irecovery...')
    code, out, err = run_cmd(['irecovery', '--log'])
    if code == 0:
        click.echo(out)
    else:
        click.echo('No fue posible extraer logs. err: ' + err)


@cli.group()
def tss():
    """Comandos relacionados con TSS/SHSH."""
    pass


@tss.command('save-blobs')
@click.option('--product', '-p', required=True, help='Product string (e.g., iPhone14,3)')
@click.option('--version', '-v', required=True, help='Versión iOS a solicitar (ej: 16.4)')
@click.option('--out', '-o', required=True, type=click.Path(file_okay=False), help='Directorio de salida')
def tss_save_blobs(product, version, out):
    """Guardar SHSH2/APTicket (usa tsschecker si está disponible)."""
    try:
        code = save_shsh2(product, version, out)
        if code == 0:
            click.echo('Blobs guardados en ' + out)
        else:
            click.echo('Error al guardar blobs. Revisa los logs.')
    except Exception as e:
        click.echo('Error: ' + str(e))


@tss.command('validate')
@click.option('--blob', '-b', required=True, type=click.Path(exists=True), help='Archivo de blob a validar')
@click.option('--target-ios', '-t', required=True, help='Versión destino a validar')
def tss_validate(blob, target_ios):
    try:
        res = validate_blob(blob, target_ios)
        for k, v in res.items():
            click.echo(f"{k}: {v}")
    except Exception as e:
        click.echo('Error: ' + str(e))


if __name__ == '__main__':
    cli()
