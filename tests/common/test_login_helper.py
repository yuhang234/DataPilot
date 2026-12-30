from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from common.login_helper import LoginHelper


def test_login_uses_finite_request_timeout(monkeypatch) -> None:
    helper = LoginHelper()
    response = Mock(status_code=200)
    response.json.return_value = {'code': 200, 'token': 'test-token'}
    post = Mock(return_value=response)
    monkeypatch.setattr(helper.session, 'post', post)

    assert helper.login(timeout=2.5) == 'test-token'
    assert post.call_args.kwargs['timeout'] == 2.5


def test_login_retries_after_request_timeout(monkeypatch) -> None:
    helper = LoginHelper()
    response = Mock(status_code=200)
    response.json.return_value = {'code': 200, 'token': 'test-token'}
    post = Mock(side_effect=[requests.Timeout, response])
    monkeypatch.setattr(helper.session, 'post', post)

    assert helper.login(max_retries=2) == 'test-token'
    assert post.call_count == 2
    assert all(call.kwargs['timeout'] == 15.0 for call in post.call_args_list)


@pytest.mark.parametrize('timeout', [0, -1, float('inf'), float('nan')])
def test_login_rejects_non_finite_or_non_positive_timeout(timeout: float) -> None:
    helper = LoginHelper()

    with pytest.raises(ValueError, match='timeout must be a finite positive number'):
        helper.login(timeout=timeout)


def test_login_retries_after_connection_error(monkeypatch) -> None:
    helper = LoginHelper()
    response = Mock(status_code=200)
    response.json.return_value = {'code': 200, 'token': 'test-token'}
    post = Mock(side_effect=[requests.ConnectionError('temporary connection reset'), response])
    monkeypatch.setattr(helper.session, 'post', post)

    assert helper.login(max_retries=2) == 'test-token'
    assert post.call_count == 2
    assert all(call.kwargs['timeout'] == 15.0 for call in post.call_args_list)


def test_login_does_not_log_server_error_message(monkeypatch, capsys) -> None:
    helper = LoginHelper()
    response = Mock(status_code=200)
    response.json.return_value = {'code': 500, 'msg': 'sensitive-token user@example.com'}
    monkeypatch.setattr(helper.session, 'post', Mock(return_value=response))

    assert helper.login(max_retries=1) is None
    output = capsys.readouterr().out
    assert 'sensitive-token' not in output
    assert 'user@example.com' not in output
    assert '服务端拒绝登录' in output


def test_login_does_not_log_raw_response_when_token_missing(monkeypatch, capsys) -> None:
    helper = LoginHelper()
    response = Mock(status_code=200)
    response.json.return_value = {
        'code': 200,
        'data': {'token': None, 'secret': 'sensitive-token'},
    }
    monkeypatch.setattr(helper.session, 'post', Mock(return_value=response))

    assert helper.login(max_retries=1) is None
    output = capsys.readouterr().out
    assert 'sensitive-token' not in output
    assert '响应中未找到token' in output


def test_login_http_error_does_not_log_response_body(monkeypatch, capsys) -> None:
    response_body_canary = 'test-http-response-secret-canary'
    helper = LoginHelper()
    monkeypatch.setattr(
        helper.session,
        'post',
        lambda *args, **kwargs: SimpleNamespace(
            status_code=500,
            text=response_body_canary,
            json=lambda: {'msg': response_body_canary},
        ),
    )

    result = helper.login(max_retries=1)
    assert result is None
    assert response_body_canary not in capsys.readouterr().out
