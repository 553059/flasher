import pytest
from flasher.backup_extractor import backup_list


def test_backup_list_requires_binary(monkeypatch):
    monkeypatch.setattr('flasher.backup_extractor.binary_exists', lambda n: False)
    with pytest.raises(EnvironmentError):
        backup_list()
