import time
import logging
import sys
import os

# Ensure client package is importable
sys.path.insert(0, os.path.dirname(__file__))

from gui_client import LoginWindow
from client import load_config, get_logger
import tkinter as tk

# add console handler for visibility
logger = get_logger('run_headless')
if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
    sh = logging.StreamHandler(sys.stdout)
    sh.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    sh.setFormatter(formatter)
    logger.addHandler(sh)

try:
    root = tk.Tk()
    root.withdraw()
    win = LoginWindow(root)
    cfg = load_config()
    homepage = cfg.get('homepage')
    logger.info('Invoking on_login_success for homepage: %s', homepage)
    win.on_login_success(homepage)
    # wait long enough for background task to run
    time.sleep(6)
    logger.info('Headless run finished')
except Exception:
    logger.exception('Headless runner failed')
finally:
    try:
        root.destroy()
    except Exception:
        pass
