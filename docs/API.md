# Ganoderma-Setaria API 文档

## 模块概述

Ganoderma-Setaria 是一套完整的网页浏览器自动化系统，包含以下核心模块：

- **browser**: 网页浏览器核心
- **automation**: 键盘鼠标控制和页面操作
- **tasks**: 任务队列管理和执行
- **server**: 加密通讯和服务器交互
- **config**: 配置管理
- **utils**: 工具函数和日志系统

## 快速开始

### 浏览器模块

```python
from ganoderma.browser.web_browser import WebBrowser

# 创建浏览器
browser = WebBrowser(headless=False)

# 导航
browser.navigate("https://www.example.com")

# 查找元素并点击
browser.click("#button-id")

# 填写表单
browser.input_text("#username", "myusername")

# 截图
browser.take_screenshot("screenshot.png")

# 关闭
browser.close()
```

### 自动化控制

```python
from ganoderma.automation.controller import AutomationController

automation = AutomationController()

# 移动鼠标
automation.move_mouse(100, 200)

# 点击
automation.click()

# 输入文字
automation.type_text("Hello World")

# 快捷键
automation.hotkey('ctrl', 'c')
```

### 任务管理

```python
from ganoderma.tasks.manager import TaskManager, TaskPriority
from ganoderma.tasks.executor import TaskExecutor

# 创建任务管理器
task_manager = TaskManager(max_concurrent=1)

# 创建任务
task_id = task_manager.create_task(
    name="示例任务",
    task_type="web_automation",
    actions=[
        {'type': 'navigate', 'url': 'https://example.com'},
        {'type': 'screenshot', 'filepath': 'result.png'}
    ],
    priority=TaskPriority.HIGH
)

# 执行任务
executor = TaskExecutor(task_manager, browser)
task = task_manager.get_next_task()
executor.execute_task(task)
```

### 服务器通讯

```python
from ganoderma.server.client import ServerClient

# 创建客户端
client = ServerClient(
    server_url="https://api.example.com",
    use_encryption=True
)

# 认证
client.authenticate("username", "password")

# 获取任务
tasks = client.fetch_tasks()

# 提交结果
client.submit_task_result(task_id, {
    'status': 'completed',
    'result': {...}
})
```

## 完整示例

```python
from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.controller import AutomationController
from ganoderma.automation.page_operator import PageOperator
from ganoderma.tasks.manager import TaskManager
from ganoderma.tasks.executor import TaskExecutor

# 初始化组件
browser = WebBrowser()
automation = AutomationController()
task_manager = TaskManager()
executor = TaskExecutor(task_manager, browser, automation)

# 创建任务
task_id = task_manager.create_task(
    name="网页自动化任务",
    task_type="web_automation",
    actions=[
        {'type': 'navigate', 'url': 'https://example.com'},
        {'type': 'wait', 'duration': 2},
        {'type': 'screenshot', 'filepath': 'screenshot.png'}
    ]
)

# 执行任务
task = task_manager.get_next_task()
if task:
    success = executor.execute_task(task)
    print(f"任务状态: {task.status.value}")

# 清理
browser.close()
```

## 配置管理

```python
from ganoderma.config.manager import get_config

config = get_config()

# 获取配置
headless = config.get('browser.headless')
timeout = config.get('server.timeout', 30)

# 设置配置
config.set('browser.headless', True)

# 保存配置
config.save('config/custom.yaml')
```

## 日志系统

```python
from ganoderma.utils.logger import get_logger

logger = get_logger()

logger.info("操作开始")
logger.warning("警告信息")
logger.error("错误信息")

try:
    # 操作
    pass
except Exception as e:
    logger.exception("发生异常")
```

详细的API文档请参考各模块源代码中的docstring注释。
