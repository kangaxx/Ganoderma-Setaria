import time
from typing import Literal

try:
    from pynput.keyboard import Controller as KeyboardController, Key
    from pynput.mouse import Controller as MouseController, Button
except Exception:
    KeyboardController = None
    MouseController = None
    Key = None
    Button = None
from logger import get_logger

logger = get_logger('input_controller')


class InputController:
    """Controls keyboard and mouse using pynput.

    Methods are synchronous and include small delays for reliability.
    """

    def __init__(self, delay: float = 0.02):
        self.delay = delay
        if KeyboardController is not None:
            self.kb = KeyboardController()
        else:
            self.kb = None
        if MouseController is not None:
            self.mouse = MouseController()
        else:
            self.mouse = None

    def type_text(self, text: str):
        """Type a string as keyboard input."""
        logger.debug('type_text called: %r', text)
        if not self.kb:
            logger.error('pynput not available for typing')
            raise RuntimeError('pynput not available')
        for ch in text:
            try:
                self.kb.press(ch)
                self.kb.release(ch)
                time.sleep(self.delay)
            except Exception:
                logger.exception('Failed to type character: %r', ch)

    def press_key(self, key: str):
        """Press and release a single key. For special keys use names like 'enter', 'tab'."""
        logger.debug('press_key called: %r', key)
        if not self.kb:
            logger.error('pynput not available for key press')
            raise RuntimeError('pynput not available')
        special = {
            'enter': Key.enter,
            'tab': Key.tab,
            'esc': Key.esc,
            'space': Key.space,
            'backspace': Key.backspace,
        }
        k = special.get(key.lower(), None)
        if k is None:
            # send as literal character
            self.kb.press(key)
            self.kb.release(key)
        else:
            self.kb.press(k)
            self.kb.release(k)
        time.sleep(self.delay)

    def move_mouse(self, x: int, y: int):
        """Move mouse to (x, y) absolute coordinates."""
        logger.debug('move_mouse called: (%s, %s)', x, y)
        if not self.mouse:
            logger.error('pynput not available for mouse move')
            raise RuntimeError('pynput not available')
        try:
            self.mouse.position = (x, y)
            time.sleep(self.delay)
        except Exception:
            logger.exception('Failed to move mouse to (%s,%s)', x, y)

    def move_mouse_relative(self, dx: int, dy: int):
        """Move mouse relative by (dx, dy)."""
        logger.debug('move_mouse_relative called: dx=%s dy=%s', dx, dy)
        if not self.mouse:
            logger.error('pynput not available for relative move')
            raise RuntimeError('pynput not available')
        try:
            x, y = self.mouse.position
            self.mouse.position = (x + dx, y + dy)
            time.sleep(self.delay)
        except Exception:
            logger.exception('Failed to move mouse relatively dx=%s dy=%s', dx, dy)

    def click(self, button: Literal['left', 'right']='left', count: int = 1):
        """Click mouse button."""
        logger.debug('click called: button=%s count=%s', button, count)
        if not self.mouse:
            logger.error('pynput not available for click')
            raise RuntimeError('pynput not available')
        try:
            btn = Button.left if button == 'left' else Button.right
            for _ in range(count):
                self.mouse.click(btn)
                time.sleep(self.delay)
        except Exception:
            logger.exception('Failed to click button=%s count=%s', button, count)

    def scroll(self, dx: int = 0, dy: int = 0):
        """Scroll the mouse wheel (dx horizontal, dy vertical)."""
        logger.debug('scroll called: dx=%s dy=%s', dx, dy)
        if not self.mouse:
            logger.error('pynput not available for scroll')
            raise RuntimeError('pynput not available')
        try:
            self.mouse.scroll(dx, dy)
            time.sleep(self.delay)
        except Exception:
            logger.exception('Failed to scroll dx=%s dy=%s', dx, dy)
