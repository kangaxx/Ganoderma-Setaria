"""
Web browser implementation using Selenium WebDriver.
Provides web page display and interaction capabilities.
"""

import time
import os
from typing import Optional, List, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

from ganoderma.utils.logger import get_logger


class WebBrowser:
    """Web browser with automation capabilities."""
    
    def __init__(self, headless: bool = False, window_size: Dict[str, int] = None,
                 user_agent: str = None, download_dir: str = None):
        """
        Initialize web browser.
        
        Args:
            headless: Run browser in headless mode
            window_size: Browser window size dict with 'width' and 'height'
            user_agent: Custom user agent string
            download_dir: Directory for downloads
        """
        self.logger = get_logger()
        self.driver: Optional[webdriver.Chrome] = None
        self.headless = headless
        self.window_size = window_size or {'width': 1920, 'height': 1080}
        self.user_agent = user_agent
        self.download_dir = download_dir or os.path.join(os.getcwd(), 'downloads')
        
        self._init_driver()
    
    def _init_driver(self):
        """Initialize Chrome WebDriver with options."""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument('--headless')
            
            chrome_options.add_argument(f'--window-size={self.window_size["width"]},{self.window_size["height"]}')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            
            if self.user_agent:
                chrome_options.add_argument(f'user-agent={self.user_agent}')
            
            # Set download directory
            prefs = {
                'download.default_directory': self.download_dir,
                'download.prompt_for_download': False,
                'download.directory_upgrade': True,
                'safebrowsing.enabled': True
            }
            chrome_options.add_experimental_option('prefs', prefs)
            
            # Hide automation flags
            chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to hide webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.logger.info("WebDriver initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def navigate(self, url: str, wait_time: int = 10):
        """
        Navigate to URL.
        
        Args:
            url: Target URL
            wait_time: Time to wait for page load
        """
        try:
            self.logger.info(f"Navigating to {url}")
            self.driver.get(url)
            time.sleep(wait_time * 0.1)  # Brief wait for initial load
            self.logger.info(f"Successfully navigated to {url}")
        except Exception as e:
            self.logger.error(f"Failed to navigate to {url}: {e}")
            raise
    
    def find_element(self, selector: str, by: str = By.CSS_SELECTOR, 
                     timeout: int = 10) -> Any:
        """
        Find element on page.
        
        Args:
            selector: Element selector
            by: Selector type (CSS_SELECTOR, XPATH, ID, etc.)
            timeout: Wait timeout in seconds
            
        Returns:
            WebElement if found
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return element
        except TimeoutException:
            self.logger.error(f"Element not found: {selector}")
            raise
    
    def find_elements(self, selector: str, by: str = By.CSS_SELECTOR) -> List[Any]:
        """
        Find multiple elements on page.
        
        Args:
            selector: Element selector
            by: Selector type
            
        Returns:
            List of WebElements
        """
        try:
            return self.driver.find_elements(by, selector)
        except Exception as e:
            self.logger.error(f"Failed to find elements: {e}")
            return []
    
    def click(self, selector: str, by: str = By.CSS_SELECTOR, timeout: int = 10):
        """
        Click element.
        
        Args:
            selector: Element selector
            by: Selector type
            timeout: Wait timeout
        """
        try:
            element = self.find_element(selector, by, timeout)
            element.click()
            self.logger.info(f"Clicked element: {selector}")
        except Exception as e:
            self.logger.error(f"Failed to click element {selector}: {e}")
            raise
    
    def input_text(self, selector: str, text: str, by: str = By.CSS_SELECTOR,
                   timeout: int = 10, clear_first: bool = True):
        """
        Input text into element.
        
        Args:
            selector: Element selector
            text: Text to input
            by: Selector type
            timeout: Wait timeout
            clear_first: Clear existing text before input
        """
        try:
            element = self.find_element(selector, by, timeout)
            if clear_first:
                element.clear()
            element.send_keys(text)
            self.logger.info(f"Input text into element: {selector}")
        except Exception as e:
            self.logger.error(f"Failed to input text into {selector}: {e}")
            raise
    
    def execute_script(self, script: str, *args) -> Any:
        """
        Execute JavaScript.
        
        Args:
            script: JavaScript code
            *args: Arguments for the script
            
        Returns:
            Script result
        """
        try:
            return self.driver.execute_script(script, *args)
        except Exception as e:
            self.logger.error(f"Failed to execute script: {e}")
            raise
    
    def get_page_source(self) -> str:
        """Get current page HTML source."""
        return self.driver.page_source
    
    def get_current_url(self) -> str:
        """Get current URL."""
        return self.driver.current_url
    
    def take_screenshot(self, filepath: str) -> bool:
        """
        Take screenshot of current page.
        
        Args:
            filepath: Path to save screenshot
            
        Returns:
            True if successful
        """
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            self.driver.save_screenshot(filepath)
            self.logger.info(f"Screenshot saved to {filepath}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            return False
    
    def wait_for_element(self, selector: str, by: str = By.CSS_SELECTOR,
                        timeout: int = 10) -> bool:
        """
        Wait for element to appear.
        
        Args:
            selector: Element selector
            by: Selector type
            timeout: Wait timeout
            
        Returns:
            True if element appears
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return True
        except TimeoutException:
            return False
    
    def switch_to_frame(self, frame_reference):
        """
        Switch to iframe.
        
        Args:
            frame_reference: Frame index, name, or WebElement
        """
        try:
            self.driver.switch_to.frame(frame_reference)
            self.logger.info(f"Switched to frame: {frame_reference}")
        except Exception as e:
            self.logger.error(f"Failed to switch to frame: {e}")
            raise
    
    def switch_to_default_content(self):
        """Switch back to main document."""
        self.driver.switch_to.default_content()
    
    def get_cookies(self) -> List[Dict]:
        """Get all cookies."""
        return self.driver.get_cookies()
    
    def add_cookie(self, cookie: Dict):
        """
        Add cookie.
        
        Args:
            cookie: Cookie dict with 'name' and 'value'
        """
        self.driver.add_cookie(cookie)
    
    def delete_all_cookies(self):
        """Delete all cookies."""
        self.driver.delete_all_cookies()
    
    def close(self):
        """Close browser."""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("Browser closed")
            except Exception as e:
                self.logger.error(f"Error closing browser: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
