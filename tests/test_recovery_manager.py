import types
import sys

from flasher.recovery_manager import scan, _try_pymobiledevice3_scan, _cmd_scan


def test_try_pymobiledevice3_scan(monkeypatch):
    fake_dev = types.SimpleNamespace(udid='UDID123', product='iPhoneTest', recovery=True)
    fake_mod = types.SimpleNamespace(get_usb_devices=lambda: [fake_dev])
    monkeypatch.setitem(sys.modules, 'pymobiledevice3', fake_mod)

    res = _try_pymobiledevice3_scan()
    assert res is not None
    assert isinstance(res, list)
    assert res[0]['udid'] == 'UDID123'


def test_cmd_scan_fallback(monkeypatch):
    # Force binary_exists to always true and return sample outputs
    monkeypatch.setattr('flasher.recovery_manager.binary_exists', lambda n: True)
    def fake_run(cmd, timeout=5):
        return 0, 'ECID: 1234\nModel: iPhoneX\n', ''
    monkeypatch.setattr('flasher.recovery_manager.run_cmd', fake_run)

    res = _cmd_scan()
    assert any('ECID' in (v or '') or 'Model' in (v or '') for r in res for v in r.values())


def test_scan_detects_devices(monkeypatch):
    # If pymobiledevice3 present, scan should return our fake device
    fake_dev = types.SimpleNamespace(udid='U2', product='P', recovery=True)
    fake_mod = types.SimpleNamespace(get_usb_devices=lambda: [fake_dev])
    monkeypatch.setitem(sys.modules, 'pymobiledevice3', fake_mod)
    res = scan()
    assert isinstance(res, list)
    assert res[0]['udid'] == 'U2'
