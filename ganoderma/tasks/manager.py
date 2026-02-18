"""
Task management system.
Handles operation task lists with priority and scheduling.
"""

import uuid
import time
from enum import Enum
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from queue import PriorityQueue
from threading import Lock

from ganoderma.utils.logger import get_logger


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Task priority levels."""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0


@dataclass
class Task:
    """Represents an operation task."""
    
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    task_type: str = ""
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    
    # Task data
    actions: List[Dict[str, Any]] = field(default_factory=list)
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Results
    result: Any = None
    error: Optional[str] = None
    
    # Retry configuration
    max_retries: int = 0
    retry_count: int = 0
    retry_delay: float = 5.0
    
    def __lt__(self, other):
        """Compare tasks by priority for queue ordering."""
        return self.priority.value < other.priority.value


class TaskManager:
    """Manages task execution queue and lifecycle."""
    
    def __init__(self, max_concurrent: int = 1):
        """
        Initialize task manager.
        
        Args:
            max_concurrent: Maximum concurrent tasks
        """
        self.logger = get_logger()
        self.max_concurrent = max_concurrent
        
        self.tasks: Dict[str, Task] = {}
        self.task_queue: PriorityQueue = PriorityQueue()
        self.running_tasks: Dict[str, Task] = {}
        
        self.lock = Lock()
        self.is_running = False
        
        self.logger.info(f"Task manager initialized (max_concurrent={max_concurrent})")
    
    def add_task(self, task: Task) -> str:
        """
        Add task to queue.
        
        Args:
            task: Task to add
            
        Returns:
            Task ID
        """
        with self.lock:
            self.tasks[task.task_id] = task
            self.task_queue.put(task)
            self.logger.info(f"Task added: {task.task_id} - {task.name}")
            return task.task_id
    
    def create_task(self, name: str, task_type: str, actions: List[Dict[str, Any]],
                   priority: TaskPriority = TaskPriority.NORMAL,
                   parameters: Dict[str, Any] = None,
                   max_retries: int = 0) -> str:
        """
        Create and add task.
        
        Args:
            name: Task name
            task_type: Task type identifier
            actions: List of actions to execute
            priority: Task priority
            parameters: Additional parameters
            max_retries: Maximum retry attempts
            
        Returns:
            Task ID
        """
        task = Task(
            name=name,
            task_type=task_type,
            actions=actions,
            priority=priority,
            parameters=parameters or {},
            max_retries=max_retries
        )
        return self.add_task(task)
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get task by ID.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task or None
        """
        return self.tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: TaskStatus,
                          result: Any = None, error: str = None):
        """
        Update task status.
        
        Args:
            task_id: Task ID
            status: New status
            result: Task result
            error: Error message if failed
        """
        with self.lock:
            task = self.tasks.get(task_id)
            if task:
                task.status = status
                
                if status == TaskStatus.RUNNING:
                    task.started_at = datetime.now()
                    self.running_tasks[task_id] = task
                
                elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
                    task.completed_at = datetime.now()
                    if task_id in self.running_tasks:
                        del self.running_tasks[task_id]
                    
                    if status == TaskStatus.COMPLETED:
                        task.result = result
                    elif status == TaskStatus.FAILED:
                        task.error = error
                
                self.logger.info(f"Task {task_id} status: {status.value}")
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel task.
        
        Args:
            task_id: Task ID
            
        Returns:
            True if cancelled
        """
        with self.lock:
            task = self.tasks.get(task_id)
            if task and task.status == TaskStatus.PENDING:
                task.status = TaskStatus.CANCELLED
                self.logger.info(f"Task cancelled: {task_id}")
                return True
            return False
    
    def get_next_task(self) -> Optional[Task]:
        """
        Get next task from queue.
        
        Returns:
            Task or None if queue is empty
        """
        if len(self.running_tasks) >= self.max_concurrent:
            return None
        
        try:
            task = self.task_queue.get_nowait()
            if task.status == TaskStatus.CANCELLED:
                return self.get_next_task()
            return task
        except Exception:
            # Queue is empty
            return None
    
    def retry_task(self, task: Task) -> bool:
        """
        Retry failed task.
        
        Args:
            task: Task to retry
            
        Returns:
            True if task will be retried
        """
        if task.retry_count < task.max_retries:
            task.retry_count += 1
            task.status = TaskStatus.PENDING
            self.task_queue.put(task)
            self.logger.info(f"Task {task.task_id} retry {task.retry_count}/{task.max_retries}")
            time.sleep(task.retry_delay)
            return True
        return False
    
    def get_task_statistics(self) -> Dict[str, int]:
        """
        Get task statistics.
        
        Returns:
            Dict with task counts by status
        """
        stats = {
            'total': len(self.tasks),
            'pending': 0,
            'running': 0,
            'completed': 0,
            'failed': 0,
            'cancelled': 0
        }
        
        for task in self.tasks.values():
            stats[task.status.value] += 1
        
        return stats
    
    def get_pending_tasks(self) -> List[Task]:
        """Get list of pending tasks."""
        return [t for t in self.tasks.values() if t.status == TaskStatus.PENDING]
    
    def get_running_tasks(self) -> List[Task]:
        """Get list of running tasks."""
        return list(self.running_tasks.values())
    
    def get_completed_tasks(self) -> List[Task]:
        """Get list of completed tasks."""
        return [t for t in self.tasks.values() if t.status == TaskStatus.COMPLETED]
    
    def get_failed_tasks(self) -> List[Task]:
        """Get list of failed tasks."""
        return [t for t in self.tasks.values() if t.status == TaskStatus.FAILED]
    
    def clear_completed_tasks(self):
        """Remove completed tasks from history."""
        with self.lock:
            completed_ids = [
                tid for tid, task in self.tasks.items()
                if task.status in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]
            ]
            for tid in completed_ids:
                del self.tasks[tid]
            self.logger.info(f"Cleared {len(completed_ids)} completed tasks")
