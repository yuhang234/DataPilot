from types import SimpleNamespace

import pytest

from common.login_helper import LoginHelper


def _response(status_code: int, payload: dict) -> SimpleNamespace:
    return SimpleNamespace(status_code=status_code, json=lambda: payload)


def test_login_returns_token_without_printing_it(monkeypatch, capsys) -> None:
    token = "test-bearer-token-canary"
    helper = LoginHelper(base_url="http://frontend.test")
    monkeypatch.setattr(
        helper.session,
        "post",
        lambda *args, **kwargs: _response(200, {"code": 200, "token": token}),
    )

    result = helper.login(
        username="test-user", password="test-password", max_retries=1
    )
    assert result == token
    assert token not in capsys.readouterr().out


@pytest.mark.parametrize(
    ("status_code", "payload", "sensitive_values"),
    [
        (
            200,
            {"code": 200, "data": {"private_value": "test-response-secret-canary"}},
            ["test-response-secret-canary"],
        ),
        (
            200,
            {"code": 500, "msg": "test-server-error-canary"},
            ["test-server-error-canary"],
        ),
    ],
)
def test_login_failure_does_not_print_response_data(
    monkeypatch, capsys, status_code, payload, sensitive_values
) -> None:
    helper = LoginHelper(base_url="http://frontend.test")
    monkeypatch.setattr(
        helper.session,
        "post",
        lambda *args, **kwargs: _response(status_code, payload),
    )

    result = helper.login(
        username="test-user", password="test-password", max_retries=1
    )
    assert result is None
    output = capsys.readouterr().out
    for sensitive_value in sensitive_values:
        assert sensitive_value not in output


def test_login_http_error_does_not_print_response_body(monkeypatch, capsys) -> None:
    response_body_canary = "test-http-response-secret-canary"
    helper = LoginHelper(base_url="http://frontend.test")
    monkeypatch.setattr(
        helper.session,
        "post",
        lambda *args, **kwargs: SimpleNamespace(
            status_code=500,
            text=response_body_canary,
            json=lambda: {"msg": response_body_canary},
        ),
    )

    result = helper.login(
        username="test-user", password="test-password", max_retries=1
    )
    assert result is None
    assert response_body_canary not in capsys.readouterr().out
