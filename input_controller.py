"""
Input controller module for keyboard and mouse operations.
Provides automation capabilities for keyboard and mouse control.
"""
import time
from typing import Tuple, Optional, List
import pyautogui
from pynput import keyboard, mouse
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController
from logger import logger


# Configure PyAutoGUI
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.1  # Pause between actions


class InputController:
    """Controller for keyboard and mouse operations."""
    
    def __init__(self):
        """Initialize input controller."""
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        self.recording = False
        self.recorded_actions = []
        logger.info("Input controller initialized")
    
    # Mouse operations
    def mouse_move(self, x: int, y: int, duration: float = 0.5):
        """
        Move mouse to position.
        
        Args:
            x: X coordinate
            y: Y coordinate
            duration: Movement duration in seconds
        """
        try:
            pyautogui.moveTo(x, y, duration=duration)
            logger.log_action("Mouse Move", {"x": x, "y": y, "duration": duration})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def mouse_move_relative(self, x: int, y: int, duration: float = 0.5):
        """
        Move mouse relative to current position.
        
        Args:
            x: X offset
            y: Y offset
            duration: Movement duration in seconds
        """
        try:
            pyautogui.moveRel(x, y, duration=duration)
            logger.log_action("Mouse Move Relative", {"x": x, "y": y, "duration": duration})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def mouse_click(self, button: str = 'left', clicks: int = 1, interval: float = 0.0):
        """
        Click mouse button.
        
        Args:
            button: Button to click ('left', 'right', 'middle')
            clicks: Number of clicks
            interval: Interval between clicks
        """
        try:
            pyautogui.click(button=button, clicks=clicks, interval=interval)
            logger.log_action("Mouse Click", {"button": button, "clicks": clicks})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def mouse_double_click(self):
        """Double click left mouse button."""
        self.mouse_click(clicks=2, interval=0.1)
    
    def mouse_right_click(self):
        """Right click mouse button."""
        self.mouse_click(button='right')
    
    def mouse_drag(self, x: int, y: int, duration: float = 0.5):
        """
        Drag mouse to position.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Drag duration in seconds
        """
        try:
            pyautogui.dragTo(x, y, duration=duration, button='left')
            logger.log_action("Mouse Drag", {"x": x, "y": y, "duration": duration})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def mouse_scroll(self, amount: int, direction: str = 'vertical'):
        """
        Scroll mouse wheel.
        
        Args:
            amount: Scroll amount (positive for up/right, negative for down/left)
            direction: Scroll direction ('vertical' or 'horizontal')
        """
        try:
            if direction == 'vertical':
                pyautogui.scroll(amount)
            else:
                pyautogui.hscroll(amount)
            logger.log_action("Mouse Scroll", {"amount": amount, "direction": direction})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """
        Get current mouse position.
        
        Returns:
            Tuple of (x, y) coordinates
        """
        return pyautogui.position()
    
    # Keyboard operations
    def keyboard_type(self, text: str, interval: float = 0.1):
        """
        Type text.
        
        Args:
            text: Text to type
            interval: Interval between keystrokes
        """
        try:
            pyautogui.write(text, interval=interval)
            logger.log_action("Keyboard Type", {"text_length": len(text)})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def keyboard_press(self, key: str):
        """
        Press and release a key.
        
        Args:
            key: Key to press
        """
        try:
            pyautogui.press(key)
            logger.log_action("Keyboard Press", {"key": key})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def keyboard_hold(self, key: str):
        """
        Hold down a key.
        
        Args:
            key: Key to hold
        """
        try:
            pyautogui.keyDown(key)
            logger.log_action("Keyboard Hold", {"key": key})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def keyboard_release(self, key: str):
        """
        Release a key.
        
        Args:
            key: Key to release
        """
        try:
            pyautogui.keyUp(key)
            logger.log_action("Keyboard Release", {"key": key})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    def keyboard_hotkey(self, *keys):
        """
        Press a hotkey combination.
        
        Args:
            *keys: Keys to press together
        """
        try:
            pyautogui.hotkey(*keys)
            logger.log_action("Keyboard Hotkey", {"keys": keys})
        except Exception as e:
            logger.log_error_with_trace(e)
    
    # Screen and window operations
    def get_screen_size(self) -> Tuple[int, int]:
        """
        Get screen size.
        
        Returns:
            Tuple of (width, height)
        """
        return pyautogui.size()
    
    def locate_on_screen(self, image_path: str, confidence: float = 0.9) -> Optional[Tuple[int, int, int, int]]:
        """
        Locate image on screen.
        
        Args:
            image_path: Path to image to locate
            confidence: Matching confidence (0-1)
            
        Returns:
            Tuple of (x, y, width, height) or None if not found
        """
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                logger.log_action("Image Located", {"image": image_path, "location": location})
            return location
        except Exception as e:
            logger.log_error_with_trace(e)
            return None
    
    def click_image(self, image_path: str, confidence: float = 0.9) -> bool:
        """
        Click on image if found on screen.
        
        Args:
            image_path: Path to image to click
            confidence: Matching confidence (0-1)
            
        Returns:
            True if clicked, False if not found
        """
        location = self.locate_on_screen(image_path, confidence)
        if location:
            center_x = location[0] + location[2] // 2
            center_y = location[1] + location[3] // 2
            self.mouse_move(center_x, center_y, duration=0.2)
            self.mouse_click()
            return True
        return False
    
    # Action recording and playback
    def start_recording(self):
        """Start recording actions."""
        self.recording = True
        self.recorded_actions = []
        logger.info("Started recording actions")
    
    def stop_recording(self) -> List[dict]:
        """
        Stop recording actions.
        
        Returns:
            List of recorded actions
        """
        self.recording = False
        logger.info(f"Stopped recording. Captured {len(self.recorded_actions)} actions")
        return self.recorded_actions
    
    def record_action(self, action_type: str, **kwargs):
        """
        Record an action.
        
        Args:
            action_type: Type of action
            **kwargs: Action parameters
        """
        if self.recording:
            action = {
                'type': action_type,
                'timestamp': time.time(),
                'params': kwargs
            }
            self.recorded_actions.append(action)
    
    def playback_actions(self, actions: List[dict], speed: float = 1.0):
        """
        Playback recorded actions.
        
        Args:
            actions: List of actions to playback
            speed: Playback speed multiplier
        """
        logger.info(f"Playing back {len(actions)} actions at {speed}x speed")
        
        start_time = None
        for action in actions:
            if start_time is None:
                start_time = action['timestamp']
            else:
                # Wait for correct timing
                delay = (action['timestamp'] - start_time) / speed
                if delay > 0:
                    time.sleep(delay)
                start_time = action['timestamp']
            
            # Execute action
            action_type = action['type']
            params = action['params']
            
            if action_type == 'mouse_move':
                self.mouse_move(**params)
            elif action_type == 'mouse_click':
                self.mouse_click(**params)
            elif action_type == 'keyboard_type':
                self.keyboard_type(**params)
            elif action_type == 'keyboard_press':
                self.keyboard_press(**params)
            # Add more action types as needed
        
        logger.info("Playback completed")
    
    def wait(self, seconds: float):
        """
        Wait for specified time.
        
        Args:
            seconds: Time to wait in seconds
        """
        time.sleep(seconds)
        logger.log_action("Wait", {"seconds": seconds})


# Global input controller instance
input_controller = InputController()
