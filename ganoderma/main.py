"""
Main application entry point.
Coordinates all components and handles the main execution loop.
"""

import sys
import time
import signal
import argparse
from typing import Optional

from ganoderma.config.manager import init_config, get_config
from ganoderma.utils.logger import init_logger, get_logger
from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.controller import AutomationController
from ganoderma.tasks.manager import TaskManager, TaskPriority
from ganoderma.tasks.executor import TaskExecutor
from ganoderma.server.client import ServerClient
from ganoderma.server.encryption import EncryptionManager


class GanodermaApp:
    """Main application class."""
    
    def __init__(self, config_path: str = None):
        """
        Initialize application.
        
        Args:
            config_path: Path to configuration file
        """
        # Initialize configuration
        init_config(config_path)
        self.config = get_config()
        
        # Initialize logger
        init_logger(
            log_file=self.config.get('logging.file'),
            level=self.config.get('logging.level'),
            max_bytes=self.config.get('logging.max_size'),
            backup_count=self.config.get('logging.backup_count')
        )
        self.logger = get_logger()
        
        self.logger.info("=" * 60)
        self.logger.info("Ganoderma-Setaria Application Starting")
        self.logger.info("=" * 60)
        
        # Initialize components
        self.task_manager: Optional[TaskManager] = None
        self.task_executor: Optional[TaskExecutor] = None
        self.server_client: Optional[ServerClient] = None
        self.browser: Optional[WebBrowser] = None
        self.automation: Optional[AutomationController] = None
        
        self.running = False
        self._init_components()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _init_components(self):
        """Initialize all application components."""
        try:
            # Task management
            max_concurrent = self.config.get('tasks.max_concurrent', 1)
            self.task_manager = TaskManager(max_concurrent=max_concurrent)
            
            # Browser
            browser_config = self.config.get('browser', {})
            self.browser = WebBrowser(
                headless=browser_config.get('headless', False),
                window_size=browser_config.get('window_size'),
                user_agent=browser_config.get('user_agent'),
                download_dir=browser_config.get('download_dir')
            )
            
            # Automation
            automation_config = self.config.get('automation', {})
            self.automation = AutomationController(
                action_delay=automation_config.get('action_delay', 0.5),
                mouse_speed=automation_config.get('mouse_speed', 0.3)
            )
            
            # Task executor
            self.task_executor = TaskExecutor(
                self.task_manager,
                self.browser,
                self.automation
            )
            
            # Server client
            server_config = self.config.get('server', {})
            encryption_enabled = server_config.get('encryption', {}).get('enabled', True)
            encryption_key = None
            
            if encryption_enabled:
                # In production, load key from environment variable or secure storage
                # For now, use a deterministic key based on configuration
                # This should be replaced with proper key management in production
                import os
                key_env = os.environ.get('GANODERMA_ENCRYPTION_KEY')
                if key_env:
                    import base64
                    encryption_key = base64.b64decode(key_env)
                    self.logger.info("Loaded encryption key from environment")
                else:
                    self.logger.warning("No encryption key configured. Server communication may not work properly.")
                    self.logger.warning("Set GANODERMA_ENCRYPTION_KEY environment variable with base64-encoded key.")
            
            self.server_client = ServerClient(
                server_url=server_config.get('url', 'http://localhost:8000'),
                encryption_key=encryption_key,
                timeout=server_config.get('timeout', 30),
                retry_attempts=server_config.get('retry_attempts', 3),
                retry_delay=server_config.get('retry_delay', 5),
                use_encryption=encryption_enabled
            )
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate with server.
        
        Args:
            username: Username
            password: Password
            
        Returns:
            True if authenticated
        """
        return self.server_client.authenticate(username, password)
    
    def fetch_and_execute_tasks(self):
        """Fetch tasks from server and execute them."""
        try:
            # Fetch tasks from server
            server_tasks = self.server_client.fetch_tasks()
            
            if not server_tasks:
                self.logger.debug("No tasks received from server")
                return
            
            # Add tasks to manager
            for task_data in server_tasks:
                task_id = self.task_manager.create_task(
                    name=task_data.get('name', 'Unnamed Task'),
                    task_type=task_data.get('type', 'web_automation'),
                    actions=task_data.get('actions', []),
                    priority=TaskPriority[task_data.get('priority', 'NORMAL')],
                    parameters=task_data.get('parameters', {}),
                    max_retries=task_data.get('max_retries', 0)
                )
                
                self.logger.info(f"Added task from server: {task_id}")
            
            # Execute tasks
            while self.running:
                task = self.task_manager.get_next_task()
                
                if not task:
                    break
                
                # Execute task
                success = self.task_executor.execute_task(task)
                
                # Send result to server
                result_data = {
                    'task_id': task.task_id,
                    'status': task.status.value,
                    'result': task.result,
                    'error': task.error,
                    'started_at': task.started_at.isoformat() if task.started_at else None,
                    'completed_at': task.completed_at.isoformat() if task.completed_at else None
                }
                
                self.server_client.submit_task_result(task.task_id, result_data)
                
        except Exception as e:
            self.logger.error(f"Error in task execution loop: {e}")
    
    def run(self, interval: int = 10):
        """
        Run main application loop.
        
        Args:
            interval: Polling interval in seconds
        """
        self.logger.info("Starting main application loop")
        self.running = True
        
        try:
            while self.running:
                # Check server connection
                if self.server_client.check_connection():
                    # Fetch and execute tasks
                    self.fetch_and_execute_tasks()
                    
                    # Send heartbeat
                    stats = self.task_manager.get_task_statistics()
                    self.server_client.send_heartbeat({
                        'status': 'running',
                        'tasks': stats
                    })
                else:
                    self.logger.warning("Server connection lost")
                
                # Wait before next poll
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Application error: {e}")
        finally:
            self.shutdown()
    
    def run_local_task(self, task_type: str, actions: list, parameters: dict = None):
        """
        Run a local task without server.
        
        Args:
            task_type: Task type
            actions: List of actions
            parameters: Task parameters
        """
        self.logger.info("Running local task")
        
        task_id = self.task_manager.create_task(
            name="Local Task",
            task_type=task_type,
            actions=actions,
            parameters=parameters or {}
        )
        
        task = self.task_manager.get_task(task_id)
        self.task_executor.execute_task(task)
        
        self.logger.info(f"Local task completed: {task.status.value}")
        return task
    
    def shutdown(self):
        """Shutdown application and cleanup resources."""
        self.logger.info("Shutting down application...")
        self.running = False
        
        if self.task_executor:
            self.task_executor.cleanup()
        
        if self.browser:
            self.browser.close()
        
        self.logger.info("Application shutdown complete")
        self.logger.info("=" * 60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Ganoderma-Setaria: Private Web Browser with Automation'
    )
    parser.add_argument(
        '-c', '--config',
        help='Path to configuration file',
        default=None
    )
    parser.add_argument(
        '-u', '--username',
        help='Username for server authentication',
        default=None
    )
    parser.add_argument(
        '-p', '--password',
        help='Password for server authentication',
        default=None
    )
    parser.add_argument(
        '--local',
        action='store_true',
        help='Run in local mode without server connection'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=10,
        help='Task polling interval in seconds (default: 10)'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize application
        app = GanodermaApp(config_path=args.config)
        
        if not args.local:
            # Authenticate if credentials provided
            if args.username and args.password:
                if not app.authenticate(args.username, args.password):
                    print("Authentication failed")
                    sys.exit(1)
            
            # Run main loop
            app.run(interval=args.interval)
        else:
            # Local mode - run demo task
            print("Running in local mode (no server connection)")
            
            demo_actions = [
                {
                    'type': 'navigate',
                    'url': 'https://www.example.com'
                },
                {
                    'type': 'screenshot',
                    'filepath': 'screenshots/demo.png'
                }
            ]
            
            app.run_local_task('web_automation', demo_actions)
            app.shutdown()
            
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
