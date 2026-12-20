"""Tests for api module"""
# pylint: disable=redefined-outer-name
import pytest

from api import APIClient


@pytest.fixture
def client():
    """API Client fixture"""
    return APIClient()


def test_get_endpoints(client):
    """Test if all endpoints are available"""
    response = client.get_endpoints()
    assert response['version'] == '1.0.0'
    assert response['status'] == 'OK'
    required_endpoints = [
        'login', 'refreshToken', 'getUserV2', 'getBusinessPartnerById', 'getProductById',
        'postbox', 'getPostboxDoc'
    ]
    for endpoint in required_endpoints:
        assert endpoint in response['endpoints']


def test_fetch_token_includes_device_id_and_web_origin(client, monkeypatch):
    """Login request includes the device identifier and expected web headers."""
    captured = {}

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                'AuthenticationResult': {
                    'AccessToken': 'access',
                    'RefreshToken': 'refresh',
                    'IdToken': 'id',
                    'ExpiresIn': 3600,
                }
            }

    def fake_rest_call(method, path, options):
        captured.update(method=method, path=path, options=options)
        return Response()

    monkeypatch.setattr(client, 'rest_call', fake_rest_call)

    assert client.fetch_token('user@example.com', 'password')
    assert captured['method'] == 'POST'
    assert captured['path'] == '/auth/token'
    assert captured['options']['json_data'] == {
        'username': 'user@example.com',
        'password': 'password',
        'deviceId': client.device_id,
    }
    assert captured['options']['headers']['origin'] == 'https://banking.quirion.de'
    assert captured['options']['headers']['referer'] == 'https://banking.quirion.de/'
    assert captured['options']['headers']['user-agent'].startswith('Mozilla/5.0')
    assert set(captured['options']['headers']) == {
        'accept',
        'content-type',
        'origin',
        'referer',
        'sec-ch-ua',
        'sec-ch-ua-mobile',
        'sec-ch-ua-platform',
        'sec-fetch-dest',
        'sec-fetch-mode',
        'sec-fetch-site',
        'sec-gpc',
        'user-agent',
    }


def test_device_id_can_be_configured():
    """A device ID from the working web request can be reused."""
    device_id = '12345678-1234-5678-1234-567812345678'

    assert APIClient(device_id=device_id).device_id == device_id
