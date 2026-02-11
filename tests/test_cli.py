import subprocess
import sys


def test_help():
    code = subprocess.call([sys.executable, '-m', 'flasher.cli', '--help'])
    assert code == 0
