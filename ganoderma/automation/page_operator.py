"""
Page automation operations.
Combines browser and automation controller for high-level page operations.
"""

import time
from typing import Dict, List, Any, Optional
from selenium.webdriver.common.by import By

from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.controller import AutomationController
from ganoderma.utils.logger import get_logger


class PageOperator:
    """High-level page operation handler."""
    
    def __init__(self, browser: WebBrowser, automation: AutomationController = None):
        """
        Initialize page operator.
        
        Args:
            browser: WebBrowser instance
            automation: AutomationController instance (optional)
        """
        self.browser = browser
        self.automation = automation or AutomationController()
        self.logger = get_logger()
    
    def fill_form(self, form_data: Dict[str, Any], submit: bool = False,
                  submit_selector: str = None):
        """
        Fill form with data.
        
        Args:
            form_data: Dict mapping selectors to values
            submit: Whether to submit form after filling
            submit_selector: Submit button selector
        """
        try:
            self.logger.info("Filling form...")
            
            for selector, value in form_data.items():
                if isinstance(value, dict):
                    # Handle special input types
                    input_type = value.get('type', 'text')
                    actual_value = value.get('value')
                    by = value.get('by', By.CSS_SELECTOR)
                    
                    if input_type == 'select':
                        self._select_option(selector, actual_value, by)
                    elif input_type == 'checkbox':
                        self._set_checkbox(selector, actual_value, by)
                    elif input_type == 'radio':
                        self._select_radio(selector, actual_value, by)
                    else:
                        self.browser.input_text(selector, actual_value, by)
                else:
                    # Simple text input
                    self.browser.input_text(selector, value)
                
                time.sleep(0.2)  # Brief delay between inputs
            
            if submit and submit_selector:
                self.browser.click(submit_selector)
                self.logger.info("Form submitted")
            
            self.logger.info("Form filled successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to fill form: {e}")
            raise
    
    def _select_option(self, selector: str, value: str, by: str = By.CSS_SELECTOR):
        """Select option from dropdown."""
        element = self.browser.find_element(selector, by)
        from selenium.webdriver.support.ui import Select
        select = Select(element)
        select.select_by_visible_text(value)
    
    def _set_checkbox(self, selector: str, checked: bool, by: str = By.CSS_SELECTOR):
        """Set checkbox state."""
        element = self.browser.find_element(selector, by)
        if element.is_selected() != checked:
            element.click()
    
    def _select_radio(self, selector: str, value: str, by: str = By.CSS_SELECTOR):
        """Select radio button."""
        elements = self.browser.find_elements(selector, by)
        for element in elements:
            if element.get_attribute('value') == value:
                element.click()
                break
    
    def click_button(self, selector: str, by: str = By.CSS_SELECTOR,
                     wait_after: float = 1.0):
        """
        Click button and wait.
        
        Args:
            selector: Button selector
            by: Selector type
            wait_after: Time to wait after click
        """
        try:
            self.browser.click(selector, by)
            time.sleep(wait_after)
            self.logger.info(f"Clicked button: {selector}")
        except Exception as e:
            self.logger.error(f"Failed to click button: {e}")
            raise
    
    def extract_data(self, selectors: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract data from page.
        
        Args:
            selectors: Dict mapping field names to selector configs
                      Format: {'field_name': {'selector': 'css', 'attribute': 'text'}}
        
        Returns:
            Dict of extracted data
        """
        data = {}
        
        try:
            for field_name, config in selectors.items():
                selector = config.get('selector')
                by = config.get('by', By.CSS_SELECTOR)
                attribute = config.get('attribute', 'text')
                multiple = config.get('multiple', False)
                
                if multiple:
                    elements = self.browser.find_elements(selector, by)
                    if attribute == 'text':
                        data[field_name] = [e.text for e in elements]
                    else:
                        data[field_name] = [e.get_attribute(attribute) for e in elements]
                else:
                    element = self.browser.find_element(selector, by)
                    if attribute == 'text':
                        data[field_name] = element.text
                    else:
                        data[field_name] = element.get_attribute(attribute)
            
            self.logger.info(f"Extracted data: {list(data.keys())}")
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to extract data: {e}")
            raise
    
    def wait_for_page_load(self, timeout: int = 30):
        """
        Wait for page to fully load.
        
        Args:
            timeout: Maximum wait time in seconds
        """
        try:
            self.browser.driver.implicitly_wait(timeout)
            # Wait for document ready state
            self.browser.execute_script(
                "return document.readyState"
            )
            self.logger.debug("Page loaded")
        except Exception as e:
            self.logger.error(f"Page load timeout: {e}")
            raise
    
    def scroll_to_element(self, selector: str, by: str = By.CSS_SELECTOR):
        """
        Scroll to element.
        
        Args:
            selector: Element selector
            by: Selector type
        """
        try:
            element = self.browser.find_element(selector, by)
            self.browser.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            self.logger.debug(f"Scrolled to element: {selector}")
        except Exception as e:
            self.logger.error(f"Failed to scroll to element: {e}")
            raise
    
    def scroll_page(self, direction: str = 'down', amount: int = 300):
        """
        Scroll page.
        
        Args:
            direction: 'up' or 'down'
            amount: Scroll amount in pixels
        """
        try:
            if direction == 'down':
                self.browser.execute_script(f"window.scrollBy(0, {amount});")
            else:
                self.browser.execute_script(f"window.scrollBy(0, -{amount});")
            time.sleep(0.3)
            self.logger.debug(f"Scrolled {direction} by {amount}px")
        except Exception as e:
            self.logger.error(f"Failed to scroll page: {e}")
            raise
    
    def handle_alert(self, action: str = 'accept', text: str = None) -> Optional[str]:
        """
        Handle JavaScript alert.
        
        Args:
            action: 'accept', 'dismiss', or 'text' (to get alert text)
            text: Text to send to prompt (if applicable)
            
        Returns:
            Alert text if action is 'text'
        """
        try:
            alert = self.browser.driver.switch_to.alert
            
            if action == 'text':
                return alert.text
            elif action == 'accept':
                alert.accept()
            elif action == 'dismiss':
                alert.dismiss()
            
            if text:
                alert.send_keys(text)
                alert.accept()
            
            self.logger.debug(f"Handled alert: {action}")
            
        except Exception as e:
            self.logger.error(f"Failed to handle alert: {e}")
            raise
    
    def switch_window(self, window_index: int = -1):
        """
        Switch to window by index.
        
        Args:
            window_index: Window index (-1 for last window)
        """
        try:
            windows = self.browser.driver.window_handles
            self.browser.driver.switch_to.window(windows[window_index])
            self.logger.debug(f"Switched to window {window_index}")
        except Exception as e:
            self.logger.error(f"Failed to switch window: {e}")
            raise
    
    def execute_action_sequence(self, actions: List[Dict[str, Any]]):
        """
        Execute sequence of actions.
        
        Args:
            actions: List of action dicts with 'type' and parameters
        """
        self.logger.info(f"Executing {len(actions)} actions...")
        
        for i, action in enumerate(actions):
            try:
                action_type = action.get('type')
                self.logger.debug(f"Action {i+1}/{len(actions)}: {action_type}")
                
                if action_type == 'navigate':
                    self.browser.navigate(action['url'])
                
                elif action_type == 'click':
                    self.click_button(action['selector'], 
                                    action.get('by', By.CSS_SELECTOR))
                
                elif action_type == 'input':
                    self.browser.input_text(action['selector'], action['text'],
                                          action.get('by', By.CSS_SELECTOR))
                
                elif action_type == 'fill_form':
                    self.fill_form(action['data'], 
                                 action.get('submit', False),
                                 action.get('submit_selector'))
                
                elif action_type == 'wait':
                    time.sleep(action.get('duration', 1))
                
                elif action_type == 'scroll':
                    self.scroll_page(action.get('direction', 'down'),
                                   action.get('amount', 300))
                
                elif action_type == 'screenshot':
                    self.browser.take_screenshot(action['filepath'])
                
                elif action_type == 'extract':
                    data = self.extract_data(action['selectors'])
                    action['result'] = data
                
                else:
                    self.logger.warning(f"Unknown action type: {action_type}")
                
                # Delay between actions
                delay = action.get('delay', 0.5)
                if delay > 0:
                    time.sleep(delay)
                
            except Exception as e:
                self.logger.error(f"Action {i+1} failed: {e}")
                if action.get('continue_on_error', False):
                    continue
                else:
                    raise
        
        self.logger.info("Action sequence completed")
