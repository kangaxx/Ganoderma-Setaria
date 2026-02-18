"""
Main application entry point for the private browser.
Integrates all modules and provides the main application interface.
"""
import sys
import signal
from PyQt5.QtCore import QUrl
from PyQt5.QtWidgets import QApplication
from browser_view import BrowserView
from crypto_comm import crypto_comm
from input_controller import input_controller
from screen_recorder import screen_recorder
from logger import logger
from config import config


class PrivateBrowserApp:
    """Main application class integrating all modules."""
    
    def __init__(self):
        """Initialize the application."""
        logger.info("=" * 60)
        logger.info("Private Browser Application Starting")
        logger.info("=" * 60)
        
        # Initialize Qt Application
        self.app = QApplication(sys.argv)
        
        # Initialize browser view
        self.browser = BrowserView()
        
        # Connect signals
        self._connect_signals()
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("Application initialized successfully")
    
    def _connect_signals(self):
        """Connect browser signals to handlers."""
        self.browser.url_changed.connect(self._on_url_changed)
        self.browser.load_started.connect(self._on_load_started)
        self.browser.load_finished.connect(self._on_load_finished)
    
    def _on_url_changed(self, url: str):
        """
        Handle URL change event.
        
        Args:
            url: New URL
        """
        logger.log_action("Browser URL Changed", {"url": url})
    
    def _on_load_started(self):
        """Handle page load start event."""
        logger.debug("Browser page load started")
    
    def _on_load_finished(self, success: bool):
        """
        Handle page load finish event.
        
        Args:
            success: Whether load was successful
        """
        if success:
            logger.debug("Browser page loaded successfully")
        else:
            logger.error("Browser page failed to load")
    
    def _signal_handler(self, signum, frame):
        """
        Handle system signals for graceful shutdown.
        
        Args:
            signum: Signal number
            frame: Current stack frame
        """
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.shutdown()
        sys.exit(0)
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate with server.
        
        Args:
            username: User username
            password: User password
            
        Returns:
            True if authentication successful
        """
        logger.info(f"Authenticating user: {username}")
        return crypto_comm.authenticate(username, password)
    
    def download_tasks(self):
        """Download tasks from server."""
        logger.info("Downloading tasks from server")
        tasks = crypto_comm.download_task_list()
        if tasks:
            logger.info(f"Downloaded {len(tasks)} tasks")
            return tasks
        else:
            logger.error("Failed to download tasks")
            return []
    
    def start_recording(self, output_file: str = None):
        """
        Start screen recording.
        
        Args:
            output_file: Output file path (auto-generated if None)
        """
        logger.info("Starting screen recording")
        screen_recorder.start_recording(output_file)
    
    def stop_recording(self) -> str:
        """
        Stop screen recording.
        
        Returns:
            Path to recorded file
        """
        logger.info("Stopping screen recording")
        return screen_recorder.stop_recording()
    
    def take_screenshot(self, output_file: str = None) -> str:
        """
        Take a screenshot.
        
        Args:
            output_file: Output file path (auto-generated if None)
            
        Returns:
            Path to screenshot file
        """
        logger.info("Taking screenshot")
        return screen_recorder.take_screenshot(output_file)
    
    def execute_mouse_action(self, action: str, **kwargs):
        """
        Execute mouse action.
        
        Args:
            action: Action type (move, click, drag, scroll, etc.)
            **kwargs: Action parameters
        """
        logger.info(f"Executing mouse action: {action}")
        
        if action == 'move':
            input_controller.mouse_move(kwargs.get('x'), kwargs.get('y'))
        elif action == 'click':
            input_controller.mouse_click(kwargs.get('button', 'left'))
        elif action == 'double_click':
            input_controller.mouse_double_click()
        elif action == 'right_click':
            input_controller.mouse_right_click()
        elif action == 'drag':
            input_controller.mouse_drag(kwargs.get('x'), kwargs.get('y'))
        elif action == 'scroll':
            input_controller.mouse_scroll(kwargs.get('amount'))
        else:
            logger.error(f"Unknown mouse action: {action}")
    
    def execute_keyboard_action(self, action: str, **kwargs):
        """
        Execute keyboard action.
        
        Args:
            action: Action type (type, press, hotkey, etc.)
            **kwargs: Action parameters
        """
        logger.info(f"Executing keyboard action: {action}")
        
        if action == 'type':
            input_controller.keyboard_type(kwargs.get('text'))
        elif action == 'press':
            input_controller.keyboard_press(kwargs.get('key'))
        elif action == 'hotkey':
            input_controller.keyboard_hotkey(*kwargs.get('keys', []))
        else:
            logger.error(f"Unknown keyboard action: {action}")
    
    def run(self, start_url: str = None):
        """
        Run the application.
        
        Args:
            start_url: Initial URL to load
        """
        logger.info("Starting application")
        
        # Show browser window
        self.browser.show()
        
        # Load start URL if provided
        if start_url:
            self.browser.load_url(QUrl(start_url))
        
        # Start Qt event loop
        exit_code = self.app.exec_()
        
        # Cleanup
        self.shutdown()
        
        logger.info(f"Application exited with code {exit_code}")
        return exit_code
    
    def shutdown(self):
        """Shutdown the application and cleanup resources."""
        logger.info("Shutting down application...")
        
        # Stop recording if in progress
        if screen_recorder.is_recording():
            screen_recorder.stop_recording()
        
        # Close communication session
        crypto_comm.close()
        
        logger.info("Application shutdown complete")


def main():
    """Main entry point."""
    # Create and run application
    app = PrivateBrowserApp()
    
    # Example: Start with a default URL
    start_url = config.get('browser.start_url', 'https://www.example.com')
    
    # Run application
    sys.exit(app.run(start_url))


if __name__ == "__main__":
    main()
