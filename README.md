Project: Ganoderma-Setaria

This workspace contains a minimal Spring Boot server and a Python client prototype.

Server (minimal):
- Location: server/
- Run: cd server && mvn spring-boot:run

Client (prototype):
- Location: client/
- Install deps: python3 -m pip install -r client/requirements.txt
- Run: python3 client/client.py

Notes:
- For demo the client and server share a static AES key (base64) — replace with secure key management.
- Server uses AES-GCM and expects payloads with `nonce` and `ciphertext` fields.
# Ganoderma-Setaria

**Ganoderma 紫芝**，象征高效稳健；**Setaria 猫尾草**，象征鼠标移动轨迹。

这是一套Python编写的私有网页浏览器软件，集成了以下核心模块：

## 核心功能模块

### 1. 网页展示 (Web Browser)
- 基于Selenium和PyQt5的现代化浏览器引擎
- 支持无头模式和图形界面模式
- 完整的DOM操作和JavaScript执行能力
- 支持Cookie管理、页面截图等功能

### 2. 键盘鼠标控制 (Input Control)
- 精确的鼠标位置控制和移动
- 支持点击、拖拽、滚动等鼠标操作
- 完整的键盘输入模拟
- 支持热键组合和特殊按键

### 3. 自动操作页面 (Page Automation)
- 自动填写表单信息
- 智能识别和点击页面元素
- 支持下拉选择、单选框、复选框等多种表单类型
- 页面数据提取和导出

### 4. 操作任务列表 (Task Management)
- 任务队列管理系统
- 支持任务优先级设置
- 任务状态跟踪和历史记录
- 自动重试机制

### 5. 与服务器加密通讯 (Encrypted Communication)
- AES-256-GCM加密算法
- 安全的任务接收和结果上传
- 实时工作日志传输
- 用户权限认证机制

## 系统架构

```
ganoderma/
├── browser/          # 浏览器模块
│   └── web_browser.py
├── automation/       # 自动化控制模块
│   ├── controller.py       # 键盘鼠标控制
│   └── page_operator.py    # 页面操作
├── tasks/            # 任务管理模块
│   ├── manager.py          # 任务管理器
│   └── executor.py         # 任务执行器
├── server/           # 服务器通讯模块
│   ├── encryption.py       # 加密工具
│   └── client.py           # 通讯客户端
├── utils/            # 工具模块
│   └── logger.py           # 日志系统
├── config/           # 配置管理
│   ├── manager.py          # 配置管理器
│   └── default.yaml        # 默认配置
└── main.py           # 主程序入口
```

## 安装

### 环境要求
- Python 3.8+
- Chrome浏览器（用于Selenium WebDriver）

### 安装步骤

1. 克隆仓库：
```bash
git clone https://github.com/kangaxx/Ganoderma-Setaria.git
cd Ganoderma-Setaria
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

或使用setup.py安装：
```bash
pip install -e .
```

## 快速开始

### 命令行使用

#### 1. 本地模式（无服务器连接）
```bash
python -m ganoderma.main --local
```

#### 2. 服务器模式（连接到远程服务器）
```bash
python -m ganoderma.main -u username -p password
```

#### 3. 自定义配置
```bash
python -m ganoderma.main -c config/custom.yaml
```

### Python API使用

#### 基础浏览器操作
```python
from ganoderma.browser.web_browser import WebBrowser

# 创建浏览器实例
browser = WebBrowser(headless=False)

# 访问网页
browser.navigate("https://www.example.com")

# 查找元素并点击
browser.click("#button-id")

# 填写表单
browser.input_text("#username", "myusername")
browser.input_text("#password", "mypassword")

# 截图
browser.take_screenshot("screenshot.png")

# 关闭浏览器
browser.close()
```

#### 自动化控制
```python
from ganoderma.automation.controller import AutomationController

# 创建自动化控制器
automation = AutomationController()

# 移动鼠标
automation.move_mouse(100, 200)

# 点击
automation.click()

# 输入文字
automation.type_text("Hello World")

# 按快捷键
automation.hotkey('ctrl', 'c')
```

#### 任务管理
```python
from ganoderma.tasks.manager import TaskManager, TaskPriority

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
from ganoderma.tasks.executor import TaskExecutor
executor = TaskExecutor(task_manager)
task = task_manager.get_next_task()
executor.execute_task(task)
```

## 示例程序

项目包含多个示例程序，位于 `examples/` 目录：

1. **basic_automation.py** - 基础网页自动化示例
2. **form_filling.py** - 表单填写示例
3. **task_execution.py** - 任务执行示例

运行示例：
```bash
python examples/basic_automation.py
```

## 配置说明

配置文件使用YAML格式，默认配置位于 `ganoderma/config/default.yaml`

主要配置项：
- `browser`: 浏览器设置（窗口大小、无头模式等）
- `automation`: 自动化设置（动作延迟、鼠标速度等）
- `server`: 服务器通讯设置（URL、加密、超时等）
- `tasks`: 任务管理设置（并发数、超时等）
- `logging`: 日志设置（级别、文件路径等）

## 安全特性

1. **AES-256-GCM加密**：所有服务器通讯数据均经过加密
2. **认证机制**：支持用户名密码认证
3. **安全的密钥派生**：使用PBKDF2进行密钥派生
4. **防自动化检测**：隐藏WebDriver特征

## 开发指南

### 项目结构
- 模块化设计，各组件独立可测试
- 使用类型提示增强代码可读性
- 完整的日志记录系统
- 配置驱动的设计模式

### 扩展功能
可以通过以下方式扩展功能：
1. 添加新的任务类型到 `TaskExecutor`
2. 实现自定义的页面操作到 `PageOperator`
3. 扩展服务器API到 `ServerClient`

## 许可证

本项目遵循MIT许可证。

## 作者

Ganoderma Team

## 贡献

欢迎提交Issue和Pull Request！
