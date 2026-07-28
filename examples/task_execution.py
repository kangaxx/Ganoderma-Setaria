#!/usr/bin/env python3
"""
Example: Task execution
Demonstrates task management and execution.
"""

from ganoderma.tasks.manager import TaskManager, TaskPriority
from ganoderma.tasks.executor import TaskExecutor
from ganoderma.browser.web_browser import WebBrowser


def main():
    print("Ganoderma-Setaria Example: Task Execution")
    print("=" * 50)
    
    # Initialize components
    print("\n1. Initializing components...")
    task_manager = TaskManager(max_concurrent=1)
    browser = WebBrowser(headless=False)
    executor = TaskExecutor(task_manager, browser)
    
    try:
        # Create a web automation task
        print("2. Creating web automation task...")
        task_id = task_manager.create_task(
            name="Example Web Task",
            task_type="web_automation",
            actions=[
                {
                    'type': 'navigate',
                    'url': 'https://www.example.com'
                },
                {
                    'type': 'wait',
                    'duration': 2
                },
                {
                    'type': 'screenshot',
                    'filepath': 'screenshots/task_example.png'
                }
            ],
            priority=TaskPriority.NORMAL
        )
        
        print(f"   Task created: {task_id}")
        
        # Get and execute task
        print("3. Executing task...")
        task = task_manager.get_next_task()
        
        if task:
            success = executor.execute_task(task)
            
            if success:
                print(f"\n✓ Task completed successfully!")
                print(f"   Status: {task.status.value}")
                print(f"   Result: {task.result}")
            else:
                print(f"\n✗ Task failed!")
                print(f"   Error: {task.error}")
        
        # Show statistics
        print("\n4. Task statistics:")
        stats = task_manager.get_task_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        executor.cleanup()
        print("\nDone!")


if __name__ == '__main__':
    main()
