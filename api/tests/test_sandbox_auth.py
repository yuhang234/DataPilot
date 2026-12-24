"""Authentication checks for the remote code-execution sandbox."""

import os
import sys
from pathlib import Path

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


@pytest.mark.parametrize('env_file', ['.env.dockermy.example', '.env.dockerpg.example'])
def test_docker_env_examples_disable_remote_sandbox_by_default(env_file):
    """Docker examples must not enable remote execution without a configured key."""
    config_path = Path(__file__).resolve().parents[1] / env_file
    config = config_path.read_text(encoding='utf-8')

    assert 'SANDBOX_ENABLED = false' in config
    assert "SANDBOX_BEARER_KEY = ''" in config


def test_dev_compose_does_not_embed_sandbox_bearer_key():
    """Development services must share only an explicitly configured key."""
    compose_path = Path(__file__).resolve().parents[2] / 'docker-compose.dev.yml'
    compose = compose_path.read_text(encoding='utf-8')

    assert 'datapilot-sandbox-dev-key' not in compose
    assert compose.count('SANDBOX_BEARER_KEY=${SANDBOX_BEARER_KEY:-}') == 3
