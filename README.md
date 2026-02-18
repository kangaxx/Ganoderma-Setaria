# Ganoderma-Setaria

Ganoderma 紫芝,象征高效稳健; Setaria 猫尾草,象征鼠标移动轨迹. 这是一款桌面控制程序,可以操作鼠标键盘完成系列操作并实现某种动作宏.

## 功能特性 (Features)

这是一个私有网页浏览器,其主要模块包括:

- **网页展示** - 基于PyQt5的私有浏览器界面,支持完整的网页渲染
- **日志记录** - 完整的操作日志记录系统,支持日志轮转和分级
- **加密通讯** - 与服务器的加密通信模块,包括:
  - 账号认证
  - 任务列表下载
  - 相关信息下载
  - 相关日志上传
- **键盘鼠标操作** - 自动化的键盘和鼠标控制
- **屏幕录制** - 屏幕录制和截图功能

## 安装 (Installation)

### 依赖要求

- Python 3.7+
- PyQt5
- 其他依赖见 requirements.txt

### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/kangaxx/Ganoderma-Setaria.git
cd Ganoderma-Setaria

# 安装依赖
pip install -r requirements.txt
```

## 配置 (Configuration)

复制示例配置文件并根据需要修改:

```bash
cp config.example.json config.json
```

配置文件包含以下部分:
- **server**: 服务器连接配置
- **logging**: 日志系统配置
- **browser**: 浏览器行为配置
- **recording**: 屏幕录制配置
- **encryption**: 加密算法配置

## 使用方法 (Usage)

### 启动应用

```bash
python main.py
```

### 模块使用示例

#### 1. 浏览器模块

```python
from browser_view import create_browser_app
from PyQt5.QtCore import QUrl

app, browser = create_browser_app()
browser.show()
browser.load_url(QUrl("https://www.example.com"))
app.exec_()
```

#### 2. 加密通讯模块

```python
from crypto_comm import crypto_comm

# 认证
success = crypto_comm.authenticate("username", "password")

# 下载任务列表
if success:
    tasks = crypto_comm.download_task_list()
    
# 上传日志
crypto_comm.upload_logs("log data")
```

#### 3. 键盘鼠标控制模块

```python
from input_controller import input_controller

# 鼠标操作
input_controller.mouse_move(100, 100)
input_controller.mouse_click()

# 键盘操作
input_controller.keyboard_type("Hello World")
input_controller.keyboard_hotkey('ctrl', 'c')
```

#### 4. 屏幕录制模块

```python
from screen_recorder import screen_recorder

# 开始录制
screen_recorder.start_recording()

# 停止录制
output_file = screen_recorder.stop_recording()

# 截图
screenshot_file = screen_recorder.take_screenshot()
```

## 项目结构 (Project Structure)

```
Ganoderma-Setaria/
├── main.py                 # 主程序入口
├── config.py              # 配置管理模块
├── logger.py              # 日志记录模块
├── crypto_comm.py         # 加密通讯模块
├── browser_view.py        # 浏览器界面模块
├── input_controller.py    # 键盘鼠标控制模块
├── screen_recorder.py     # 屏幕录制模块
├── config.example.json    # 配置文件示例
├── requirements.txt       # Python依赖
└── README.md             # 项目说明
```

## 注意事项 (Notes)

1. 本程序需要屏幕访问权限和输入控制权限
2. 加密密钥文件(encryption.key)会在首次运行时自动生成
3. 所有日志和录制文件默认保存在对应的目录中
4. 使用前请确保配置文件中的服务器地址正确

## 故障排除 (Troubleshooting)

### 依赖安装问题
```bash
# 如果 pip install 失败，尝试使用以下命令
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir

# 对于特定包的问题 (如 PyQt5)
pip install PyQt5==5.15.0
```

### GUI 无法显示
- 确保安装了 X11 或相应的图形环境
- 在 Linux 上可能需要安装: `sudo apt-get install python3-pyqt5`
- 在 macOS 上可能需要: `brew install pyqt5`

### 权限问题
```bash
# Linux/macOS 赋予脚本执行权限
chmod +x install.sh

# 屏幕录制可能需要额外权限
# macOS: 系统偏好设置 > 安全性与隐私 > 屏幕录制
# Linux: 可能需要 xhost 权限
```

### 更多帮助
- 查看 `examples.py` 获取使用示例
- 查看 `IMPLEMENTATION.md` 获取实现细节
- 查看 `ARCHITECTURE.md` 了解系统架构

## 许可证 (License)

MIT License
