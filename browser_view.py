"""
Browser view module for web page display.
Provides a private browsing experience with custom controls.
"""
import sys
from typing import Optional
from PyQt5.QtCore import QUrl, Qt, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                              QHBoxLayout, QLineEdit, QPushButton, QProgressBar)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile, QWebEnginePage
from config import config
from logger import logger


class PrivateBrowserPage(QWebEnginePage):
    """Custom web page with privacy features."""
    
    def __init__(self, profile: QWebEngineProfile, parent=None):
        """
        Initialize private browser page.
        
        Args:
            profile: Web engine profile
            parent: Parent widget
        """
        super().__init__(profile, parent)
    
    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        """
        Handle JavaScript console messages.
        
        Args:
            level: Message level
            message: Console message
            lineNumber: Line number
            sourceID: Source ID
        """
        logger.debug(f"JS Console [{sourceID}:{lineNumber}]: {message}")


class BrowserView(QMainWindow):
    """Main browser window with web view."""
    
    # Signals
    url_changed = pyqtSignal(str)
    load_started = pyqtSignal()
    load_finished = pyqtSignal(bool)
    
    def __init__(self):
        """Initialize browser view."""
        super().__init__()
        
        # Setup profile for private browsing
        self.profile = QWebEngineProfile()
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.NoPersistentCookies
        )
        self.profile.setHttpCacheType(QWebEngineProfile.NoCache)
        
        # Set custom user agent
        user_agent = config.get('browser.user_agent', 'PrivateBrowser/1.0')
        self.profile.setHttpUserAgent(user_agent)
        
        self._init_ui()
        logger.info("Browser view initialized")
    
    def _init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle("Private Browser")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # Navigation bar
        nav_bar = self._create_nav_bar()
        layout.addLayout(nav_bar)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Web view
        self.web_view = QWebEngineView()
        self.web_view.setPage(PrivateBrowserPage(self.profile, self.web_view))
        layout.addWidget(self.web_view)
        
        # Connect signals
        self.web_view.urlChanged.connect(self._on_url_changed)
        self.web_view.loadStarted.connect(self._on_load_started)
        self.web_view.loadProgress.connect(self._on_load_progress)
        self.web_view.loadFinished.connect(self._on_load_finished)
    
    def _create_nav_bar(self) -> QHBoxLayout:
        """
        Create navigation bar.
        
        Returns:
            Navigation bar layout
        """
        nav_bar = QHBoxLayout()
        
        # Back button
        self.back_btn = QPushButton("←")
        self.back_btn.setFixedWidth(40)
        self.back_btn.clicked.connect(self.web_view.back)
        nav_bar.addWidget(self.back_btn)
        
        # Forward button
        self.forward_btn = QPushButton("→")
        self.forward_btn.setFixedWidth(40)
        self.forward_btn.clicked.connect(self.web_view.forward)
        nav_bar.addWidget(self.forward_btn)
        
        # Reload button
        self.reload_btn = QPushButton("↻")
        self.reload_btn.setFixedWidth(40)
        self.reload_btn.clicked.connect(self.web_view.reload)
        nav_bar.addWidget(self.reload_btn)
        
        # URL bar
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL...")
        self.url_bar.returnPressed.connect(self._navigate_to_url)
        nav_bar.addWidget(self.url_bar)
        
        # Go button
        self.go_btn = QPushButton("Go")
        self.go_btn.setFixedWidth(50)
        self.go_btn.clicked.connect(self._navigate_to_url)
        nav_bar.addWidget(self.go_btn)
        
        return nav_bar
    
    def _navigate_to_url(self):
        """Navigate to URL from address bar."""
        url_text = self.url_bar.text().strip()
        if not url_text:
            return
        
        # Add protocol if missing
        if not url_text.startswith(('http://', 'https://')):
            url_text = 'https://' + url_text
        
        url = QUrl(url_text)
        self.load_url(url)
    
    def _on_url_changed(self, url: QUrl):
        """
        Handle URL change.
        
        Args:
            url: New URL
        """
        url_string = url.toString()
        self.url_bar.setText(url_string)
        logger.log_action("URL Changed", {"url": url_string})
        self.url_changed.emit(url_string)
    
    def _on_load_started(self):
        """Handle load start."""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        logger.debug("Page load started")
        self.load_started.emit()
    
    def _on_load_progress(self, progress: int):
        """
        Handle load progress.
        
        Args:
            progress: Progress percentage
        """
        self.progress_bar.setValue(progress)
    
    def _on_load_finished(self, success: bool):
        """
        Handle load finish.
        
        Args:
            success: Whether load was successful
        """
        self.progress_bar.setVisible(False)
        
        if success:
            logger.log_action("Page Loaded", {"url": self.url_bar.text()})
        else:
            logger.error(f"Failed to load page: {self.url_bar.text()}")
        
        self.load_finished.emit(success)
    
    def load_url(self, url: QUrl):
        """
        Load URL in browser.
        
        Args:
            url: URL to load
        """
        self.web_view.setUrl(url)
        logger.info(f"Loading URL: {url.toString()}")
    
    def get_current_url(self) -> str:
        """
        Get current URL.
        
        Returns:
            Current URL string
        """
        return self.web_view.url().toString()
    
    def execute_javascript(self, script: str):
        """
        Execute JavaScript in the page.
        
        Args:
            script: JavaScript code to execute
        """
        self.web_view.page().runJavaScript(script)
        logger.log_action("Execute JavaScript", {"script_length": len(script)})


def create_browser_app() -> tuple:
    """
    Create browser application.
    
    Returns:
        Tuple of (QApplication, BrowserView)
    """
    app = QApplication(sys.argv)
    browser = BrowserView()
    return app, browser


if __name__ == "__main__":
    app, browser = create_browser_app()
    browser.show()
    browser.load_url(QUrl("https://www.example.com"))
    sys.exit(app.exec_())
