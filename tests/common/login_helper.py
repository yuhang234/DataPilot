import math

import requests

from common.config import Config


class LoginHelper:
    """
    登录辅助类
    """

    def __init__(self, base_url: str = Config.frontend_url) -> None:
        self.base_url = base_url
        self.session = requests.Session()

    def login(
        self,
        username: str = 'admin',
        password: str = 'admin123',
        max_retries: int = 3,
        timeout: float = 15.0,
    ) -> str | None:
        """
        执行登录操作（在测试环境中，验证码已禁用）。

        每次请求设置有限超时，避免测试套件因认证服务无响应而无限挂起。
        """
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout must be a finite positive number')

        for _attempt in range(max_retries):
            # 在测试环境中，验证码已禁用，所以直接登录
            login_data = {'username': username, 'password': password}
            headers = {'Content-Type': 'application/x-www-form-urlencoded', 'Referer': f'{self.base_url}/login'}

            try:
                response = self.session.post(
                    f'{Config.backend_url}/login',
                    data=login_data,
                    headers=headers,
                    timeout=timeout,
                )
            except requests.Timeout:
                print('登录请求超时')
                continue
            except requests.ConnectionError:
                # Connection resets/refusals can be transient in containerized CI.
                # Do not log exception details because they may contain request data.
                print('登录请求连接失败')
                continue

            http_ok = 200
            if response.status_code == http_ok:
                result = response.json()
                # 检查登录是否成功 - 可能是 code=200 或 success=true
                if result.get('code') == http_ok or result.get('success'):
                    # 尝试从不同可能的位置获取token
                    token = result.get('token')
                    if not token:
                        token = result.get('data', {}).get('token')

                    if token:
                        print('登录成功')
                        return token
                    # Never log raw authentication responses; they may contain tokens or personal data.
                    print('登录失败: 响应中未找到token')
                else:
                    # Server messages are untrusted and may echo submitted credentials or PII.
                    print('登录失败: 服务端拒绝登录')
            else:
                print(f'登录请求失败: 状态码 {response.status_code}')

        print('登录失败，已达到最大重试次数')
        return None


# 使用示例
if __name__ == '__main__':
    helper = LoginHelper()
    token = helper.login()
    if token:
        # Never write bearer credentials to terminal history or CI logs.
        print('获取到登录凭据')
    else:
        print('登录失败')
