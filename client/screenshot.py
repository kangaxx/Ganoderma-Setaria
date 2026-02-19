from PIL import ImageGrab
import os
import datetime

SCREEN_DIR = os.path.join(os.path.dirname(__file__), 'screens')
os.makedirs(SCREEN_DIR, exist_ok=True)

def take_screenshot(name: str = None) -> str:
    if name is None:
        name = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    path = os.path.join(SCREEN_DIR, f"{name}.png")
    img = ImageGrab.grab()
    img.save(path)
    return path
