"""
Keyboard and mouse automation controller.
Provides low-level input control for desktop automation.
"""

import time
import pyautogui
from typing import Tuple, Optional
from pynput import mouse, keyboard
from pynput.mouse import Button
from pynput.keyboard import Key

from ganoderma.utils.logger import get_logger


class AutomationController:
    """Controller for keyboard and mouse automation."""
    
    def __init__(self, action_delay: float = 0.5, mouse_speed: float = 0.3):
        """
        Initialize automation controller.
        
        Args:
            action_delay: Delay between actions in seconds
            mouse_speed: Mouse movement speed (0-1, slower to faster)
        """
        self.logger = get_logger()
        self.action_delay = action_delay
        self.mouse_speed = mouse_speed
        
        # Configure pyautogui
        pyautogui.PAUSE = action_delay
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        
        # Initialize controllers
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        
        self.logger.info("Automation controller initialized")
    
    # Mouse operations
    def get_mouse_position(self) -> Tuple[int, int]:
        """
        Get current mouse position.
        
        Returns:
            Tuple of (x, y) coordinates
        """
        pos = pyautogui.position()
        return (pos.x, pos.y)
    
    def move_mouse(self, x: int, y: int, duration: float = None):
        """
        Move mouse to position.
        
        Args:
            x: Target x coordinate
            y: Target y coordinate
            duration: Movement duration in seconds
        """
        try:
            if duration is None:
                duration = self.mouse_speed
            pyautogui.moveTo(x, y, duration=duration)
            self.logger.debug(f"Moved mouse to ({x}, {y})")
        except Exception as e:
            self.logger.error(f"Failed to move mouse: {e}")
            raise
    
    def move_mouse_relative(self, dx: int, dy: int, duration: float = None):
        """
        Move mouse relative to current position.
        
        Args:
            dx: Horizontal movement
            dy: Vertical movement
            duration: Movement duration
        """
        try:
            if duration is None:
                duration = self.mouse_speed
            pyautogui.move(dx, dy, duration=duration)
            self.logger.debug(f"Moved mouse by ({dx}, {dy})")
        except Exception as e:
            self.logger.error(f"Failed to move mouse relatively: {e}")
            raise
    
    def click(self, x: int = None, y: int = None, button: str = 'left', 
              clicks: int = 1, interval: float = 0.1):
        """
        Click mouse button.
        
        Args:
            x: X coordinate (None for current position)
            y: Y coordinate (None for current position)
            button: Mouse button ('left', 'right', 'middle')
            clicks: Number of clicks
            interval: Interval between clicks
        """
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, clicks=clicks, interval=interval, button=button)
            else:
                pyautogui.click(clicks=clicks, interval=interval, button=button)
            self.logger.debug(f"Clicked {button} button {clicks} time(s)")
        except Exception as e:
            self.logger.error(f"Failed to click: {e}")
            raise
    
    def double_click(self, x: int = None, y: int = None):
        """
        Double click at position.
        
        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.click(x, y, clicks=2)
    
    def right_click(self, x: int = None, y: int = None):
        """
        Right click at position.
        
        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.click(x, y, button='right')
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, 
             duration: float = 1.0):
        """
        Drag from start to end position.
        
        Args:
            start_x: Start x coordinate
            start_y: Start y coordinate
            end_x: End x coordinate
            end_y: End y coordinate
            duration: Drag duration
        """
        try:
            pyautogui.moveTo(start_x, start_y, duration=self.mouse_speed)
            pyautogui.drag(end_x - start_x, end_y - start_y, duration=duration)
            self.logger.debug(f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})")
        except Exception as e:
            self.logger.error(f"Failed to drag: {e}")
            raise
    
    def scroll(self, clicks: int, x: int = None, y: int = None):
        """
        Scroll mouse wheel.
        
        Args:
            clicks: Positive for up, negative for down
            x: X coordinate (None for current position)
            y: Y coordinate (None for current position)
        """
        try:
            if x is not None and y is not None:
                pyautogui.moveTo(x, y)
            pyautogui.scroll(clicks)
            self.logger.debug(f"Scrolled {clicks} clicks")
        except Exception as e:
            self.logger.error(f"Failed to scroll: {e}")
            raise
    
    # Keyboard operations
    def type_text(self, text: str, interval: float = 0.1):
        """
        Type text.
        
        Args:
            text: Text to type
            interval: Interval between keystrokes
        """
        try:
            pyautogui.write(text, interval=interval)
            self.logger.debug(f"Typed text: {text[:50]}...")
        except Exception as e:
            self.logger.error(f"Failed to type text: {e}")
            raise
    
    def press_key(self, key: str):
        """
        Press and release a key.
        
        Args:
            key: Key name (e.g., 'enter', 'tab', 'ctrl', 'a')
        """
        try:
            pyautogui.press(key)
            self.logger.debug(f"Pressed key: {key}")
        except Exception as e:
            self.logger.error(f"Failed to press key: {e}")
            raise
    
    def key_down(self, key: str):
        """
        Press key down (without release).
        
        Args:
            key: Key name
        """
        try:
            pyautogui.keyDown(key)
            self.logger.debug(f"Key down: {key}")
        except Exception as e:
            self.logger.error(f"Failed to press key down: {e}")
            raise
    
    def key_up(self, key: str):
        """
        Release key.
        
        Args:
            key: Key name
        """
        try:
            pyautogui.keyUp(key)
            self.logger.debug(f"Key up: {key}")
        except Exception as e:
            self.logger.error(f"Failed to release key: {e}")
            raise
    
    def hotkey(self, *keys: str):
        """
        Press key combination.
        
        Args:
            *keys: Keys to press together (e.g., 'ctrl', 'c')
        """
        try:
            pyautogui.hotkey(*keys)
            self.logger.debug(f"Pressed hotkey: {'+'.join(keys)}")
        except Exception as e:
            self.logger.error(f"Failed to press hotkey: {e}")
            raise
    
    # Screen operations
    def get_screen_size(self) -> Tuple[int, int]:
        """
        Get screen size.
        
        Returns:
            Tuple of (width, height)
        """
        size = pyautogui.size()
        return (size.width, size.height)
    
    def screenshot(self, filepath: str = None, region: Tuple[int, int, int, int] = None):
        """
        Take screenshot.
        
        Args:
            filepath: Path to save screenshot (None returns PIL Image)
            region: Region to capture (left, top, width, height)
            
        Returns:
            PIL Image if filepath is None
        """
        try:
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            if filepath:
                screenshot.save(filepath)
                self.logger.info(f"Screenshot saved to {filepath}")
            else:
                return screenshot
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            raise
    
    def locate_on_screen(self, image_path: str, confidence: float = 0.9) -> Optional[Tuple[int, int, int, int]]:
        """
        Locate image on screen.
        
        Args:
            image_path: Path to image to find
            confidence: Match confidence (0-1)
            
        Returns:
            Tuple of (left, top, width, height) or None if not found
        """
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                self.logger.debug(f"Located image at {location}")
            return location
        except Exception as e:
            self.logger.debug(f"Image not found on screen: {e}")
            return None
    
    def click_image(self, image_path: str, confidence: float = 0.9) -> bool:
        """
        Find and click image on screen.
        
        Args:
            image_path: Path to image to find
            confidence: Match confidence
            
        Returns:
            True if clicked, False if not found
        """
        location = self.locate_on_screen(image_path, confidence)
        if location:
            center_x = location[0] + location[2] // 2
            center_y = location[1] + location[3] // 2
            self.click(center_x, center_y)
            return True
        return False
    
    # Utility methods
    def wait(self, seconds: float):
        """
        Wait for specified seconds.
        
        Args:
            seconds: Time to wait
        """
        time.sleep(seconds)
        self.logger.debug(f"Waited {seconds} seconds")
    
    def alert(self, text: str, title: str = "Alert", button: str = "OK"):
        """
        Show alert dialog.
        
        Args:
            text: Alert text
            title: Alert title
            button: Button text
        """
        pyautogui.alert(text=text, title=title, button=button)
