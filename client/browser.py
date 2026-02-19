import os
import requests

STORAGE_DIR = os.path.join(os.path.dirname(__file__), 'pages')
os.makedirs(STORAGE_DIR, exist_ok=True)

def save_page(url: str, name: str = None) -> str:
    r = requests.get(url, timeout=10)
    if name is None:
        name = url.replace('://', '_').replace('/', '_')
    path = os.path.join(STORAGE_DIR, f"{name}.html")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(r.text)
    return path
