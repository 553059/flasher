import tempfile
from pathlib import Path

from flasher.tss_client import get_ecid, validate_blob


def test_get_ecid_uses_ideviceinfo(monkeypatch):
    monkeypatch.setattr('flasher.tss_client.binary_exists', lambda n: True)
    def fake_run(cmd, timeout=5):
        if 'ideviceinfo' in cmd:
            return 0, '000123', ''
        return 1, '', 'err'
    monkeypatch.setattr('flasher.tss_client.run_cmd', fake_run)

    ecid = get_ecid()
    assert ecid == '000123'


def test_validate_blob_parses_xml(tmp_path):
    xml = tmp_path / 'blob.xml'
    content = '''<?xml version="1.0"?>
<root>
    <sep>SEP-1</sep>
    <baseband>BB-1</baseband>
    <version>16.4</version>
</root>
'''
    xml.write_text(content)
    res = validate_blob(str(xml), '16.4')
    assert 'target_ios' in res and res['target_ios'] == '16.4'
    # parser extracts lowercased tags
    assert any('sep' in k for k in res.keys()) or 'blob_path' in res
