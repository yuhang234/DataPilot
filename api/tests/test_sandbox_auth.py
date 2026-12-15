"""Authentication checks for the remote code-execution sandbox."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import sandbox_app


def test_auth_rejects_when_key_is_not_configured(monkeypatch):
    monkeypatch.setattr(sandbox_app, 'BEARER_KEY', '')
    with pytest.raises(sandbox_app.HTTPException) as exc:
        sandbox_app._auth('Bearer any-value')
    assert exc.value.status_code == 401


def test_auth_rejects_incorrect_bearer_key(monkeypatch):
    monkeypatch.setattr(sandbox_app, 'BEARER_KEY', 'configured-random-key')
    with pytest.raises(sandbox_app.HTTPException) as exc:
        sandbox_app._auth('Bearer incorrect-key')
    assert exc.value.status_code == 401


@pytest.mark.parametrize('authorization', ['', 'Basic configured-random-key', 'Bearer ', 'Bearer 密钥'])
def test_auth_rejects_malformed_authorization(monkeypatch, authorization):
    monkeypatch.setattr(sandbox_app, 'BEARER_KEY', 'configured-random-key')
    with pytest.raises(sandbox_app.HTTPException) as exc:
        sandbox_app._auth(authorization)
    assert exc.value.status_code == 401


def test_auth_accepts_configured_bearer_key(monkeypatch):
    monkeypatch.setattr(sandbox_app, 'BEARER_KEY', 'configured-random-key')
    assert sandbox_app._auth('Bearer configured-random-key') is None
