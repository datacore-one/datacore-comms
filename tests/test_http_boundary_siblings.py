"""Social link verification refuses private networks."""
from unittest.mock import Mock
import pytest
import link_verifier
import public_download

@pytest.mark.parametrize('ip', ['127.0.0.1', '169.254.169.254', '::1'])
def test_social_link_entry_point_cannot_probe_private_network(monkeypatch, ip):
    import socket
    from link_verifier import LinkVerifier
    monkeypatch.setattr(public_download, 'resolve', lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (ip,443))])
    connection=Mock(side_effect=AssertionError('private network accessed'))
    monkeypatch.setattr(public_download.http.client, 'HTTPSConnection', connection)
    passed, details=LinkVerifier().verify_url('https://site.example/a')
    assert not passed and details['status_code'] is None
    connection.assert_not_called()

