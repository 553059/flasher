from pathlib import Path
import tempfile

from flasher.flasher import flash_ipsw


def test_flash_ipsw_success(monkeypatch, tmp_path):
    # Create a dummy ipsw file
    f = tmp_path / 'dummy.ipsw'
    f.write_text('data')

    monkeypatch.setattr('flasher.flasher.binary_exists', lambda n: True)
    def fake_run(cmd, timeout=3600):
        return 0, 'ok', ''
    monkeypatch.setattr('flasher.flasher.run_cmd', fake_run)

    r = flash_ipsw(str(f), yes=True)
    assert r == 0


def test_flash_ipsw_file_missing():
    try:
        flash_ipsw('no-such-file.ipsw', yes=True)
        assert False, 'Should raise FileNotFoundError'
    except FileNotFoundError:
        assert True
