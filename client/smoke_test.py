from client import login_with_credentials, load_config, get_logger

logger = get_logger('smoke_test')


def run_smoke():
    print('Running smoke test: logging in as gxx/123')
    ok, info = login_with_credentials('gxx', '123')
    if not ok:
        print('Login failed')
        return 2
    print('Login succeeded:', info)
    cfg = load_config()
    homepage = cfg.get('homepage')
    print('Homepage from config:', homepage)
    return 0


if __name__ == '__main__':
    exit(run_smoke())
