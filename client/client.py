import os
import json
import webbrowser
import getpass
import requests
from crypto_utils import encrypt_json, decrypt_payload
from browser import save_page
from logger import get_logger
from screenshot import take_screenshot

logger = get_logger()

SERVER = 'http://localhost:8080/api'
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')


def authenticate(username: str, password: str):
    payload = encrypt_json({'username': username, 'password': password})
    try:
        r = requests.post(f"{SERVER}/auth", json=payload, timeout=5)
        data = r.json()
        if 'payload' in data:
            resp = decrypt_payload({'nonce': payload['nonce'], 'ciphertext': data['payload']})
            logger.info('Authenticated (server): %s', resp)
            return True, resp
    except Exception as e:
        logger.exception('Auth request failed')
    return False, None


def load_config():
    if not os.path.exists(CONFIG_PATH):
        logger.warning('Config not found, creating default config')
        default = {'homepage': 'https://example.com'}
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=2)
        return default
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def prompt_login():
    print('登录 Ganoderma 客户端')
    print('默认账号: gxx, 默认密码: 123')
    username = input('Username [gxx]: ').strip() or 'gxx'
    password = getpass.getpass('Password: ').strip()
    return login_with_credentials(username, password)


def login_with_credentials(username: str, password: str):
    # Local bypass: if user is 'gxx' accept if password == '123'
    if username == 'gxx':
        if password == '123':
            logger.info('Local login bypass succeeded for gxx')
            return True, {'user': 'gxx', 'method': 'local'}
        else:
            logger.warning('Local login failed for gxx')
            return False, None

    # Otherwise perform network authentication
    ok, resp = authenticate(username, password)
    return ok, resp


def open_main_ui():
    cfg = load_config()
    homepage = cfg.get('homepage')
    if not homepage:
        logger.error('No homepage configured')
        return
    logger.info('Opening homepage: %s', homepage)
    webbrowser.open(homepage)


def main():
    success, info = prompt_login()
    if not success:
        print('认证失败，程序退出')
        return
    print('认证成功，正在加载配置并打开主页...')
    open_main_ui()


if __name__ == '__main__':
    main()
