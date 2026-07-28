"""
Task executor.
Executes tasks using browser and automation components.
"""

from typing import Dict, Any, Optional
from ganoderma.tasks.manager import Task, TaskStatus, TaskManager
from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.page_operator import PageOperator
from ganoderma.automation.controller import AutomationController
from ganoderma.utils.logger import get_logger


class TaskExecutor:
    """Executes automation tasks."""
    
    def __init__(self, task_manager: TaskManager, 
                 browser: WebBrowser = None,
                 automation: AutomationController = None):
        """
        Initialize task executor.
        
        Args:
            task_manager: TaskManager instance
            browser: WebBrowser instance (optional, created if None)
            automation: AutomationController instance (optional)
        """
        self.logger = get_logger()
        self.task_manager = task_manager
        self.browser = browser
        self.automation = automation
        self.page_operator: Optional[PageOperator] = None
        
        if self.browser and self.automation:
            self.page_operator = PageOperator(self.browser, self.automation)
    
    def execute_task(self, task: Task) -> bool:
        """
        Execute a task.
        
        Args:
            task: Task to execute
            
        Returns:
            True if successful
        """
        self.logger.info(f"Executing task: {task.task_id} - {task.name}")
        self.task_manager.update_task_status(task.task_id, TaskStatus.RUNNING)
        
        try:
            # Initialize browser if needed
            if not self.browser:
                self.browser = WebBrowser()
                self.automation = AutomationController()
                self.page_operator = PageOperator(self.browser, self.automation)
            
            # Execute based on task type
            if task.task_type == 'web_automation':
                result = self._execute_web_automation(task)
            elif task.task_type == 'desktop_automation':
                result = self._execute_desktop_automation(task)
            elif task.task_type == 'data_extraction':
                result = self._execute_data_extraction(task)
            else:
                result = self._execute_custom_task(task)
            
            self.task_manager.update_task_status(
                task.task_id, 
                TaskStatus.COMPLETED,
                result=result
            )
            self.logger.info(f"Task completed: {task.task_id}")
            return True
            
        except Exception as e:
            error_msg = f"Task failed: {str(e)}"
            self.logger.error(error_msg)
            
            # Retry if configured
            if task.retry_count < task.max_retries:
                self.logger.info(f"Retrying task {task.task_id}...")
                self.task_manager.retry_task(task)
            else:
                self.task_manager.update_task_status(
                    task.task_id,
                    TaskStatus.FAILED,
                    error=error_msg
                )
            
            return False
    
    def _execute_web_automation(self, task: Task) -> Dict[str, Any]:
        """Execute web automation task."""
        if not self.page_operator:
            raise RuntimeError("Page operator not initialized")
        
        results = []
        
        for action in task.actions:
            action_result = None
            
            if action['type'] == 'navigate':
                self.browser.navigate(action['url'])
            
            elif action['type'] == 'fill_form':
                self.page_operator.fill_form(
                    action['data'],
                    action.get('submit', False),
                    action.get('submit_selector')
                )
            
            elif action['type'] == 'click':
                self.page_operator.click_button(action['selector'])
            
            elif action['type'] == 'extract':
                action_result = self.page_operator.extract_data(action['selectors'])
            
            elif action['type'] == 'screenshot':
                self.browser.take_screenshot(action['filepath'])
            
            elif action['type'] == 'wait':
                import time
                time.sleep(action.get('duration', 1))
            
            if action_result:
                results.append(action_result)
        
        return {'results': results}
    
    def _execute_desktop_automation(self, task: Task) -> Dict[str, Any]:
        """Execute desktop automation task."""
        if not self.automation:
            raise RuntimeError("Automation controller not initialized")
        
        results = []
        
        for action in task.actions:
            action_result = None
            
            if action['type'] == 'click':
                self.automation.click(action.get('x'), action.get('y'))
            
            elif action['type'] == 'type':
                self.automation.type_text(action['text'])
            
            elif action['type'] == 'hotkey':
                self.automation.hotkey(*action['keys'])
            
            elif action['type'] == 'move_mouse':
                self.automation.move_mouse(action['x'], action['y'])
            
            elif action['type'] == 'screenshot':
                self.automation.screenshot(action['filepath'])
            
            elif action['type'] == 'wait':
                self.automation.wait(action.get('duration', 1))
            
            if action_result:
                results.append(action_result)
        
        return {'results': results}
    
    def _execute_data_extraction(self, task: Task) -> Dict[str, Any]:
        """Execute data extraction task."""
        if not self.page_operator:
            raise RuntimeError("Page operator not initialized")
        
        # Navigate to URL if specified
        if 'url' in task.parameters:
            self.browser.navigate(task.parameters['url'])
        
        # Extract data
        selectors = task.parameters.get('selectors', {})
        data = self.page_operator.extract_data(selectors)
        
        return {'data': data}
    
    def _execute_custom_task(self, task: Task) -> Dict[str, Any]:
        """Execute custom task with action sequence."""
        if not self.page_operator:
            raise RuntimeError("Page operator not initialized")
        
        self.page_operator.execute_action_sequence(task.actions)
        
        # Collect results from actions
        results = [
            action.get('result') 
            for action in task.actions 
            if 'result' in action
        ]
        
        return {'results': results}
    
    def cleanup(self):
        """Cleanup resources."""
        if self.browser:
            self.browser.close()
            self.browser = None
        self.logger.info("Executor cleanup completed")
