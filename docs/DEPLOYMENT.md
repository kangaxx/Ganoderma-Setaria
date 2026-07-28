# Ganoderma-Setaria 部署指南

## 系统要求

### 硬件要求
- CPU: 2核心或以上
- 内存: 4GB RAM或以上
- 硬盘: 2GB可用空间

### 软件要求
- 操作系统: Linux / macOS / Windows
- Python: 3.8 或更高版本
- Chrome浏览器: 最新稳定版

## 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/kangaxx/Ganoderma-Setaria.git
cd Ganoderma-Setaria
```

### 2. 创建虚拟环境（推荐）

```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

或使用开发模式安装：

```bash
pip install -e .
```

### 4. 配置系统

复制默认配置并根据需要修改：

```bash
cp ganoderma/config/default.yaml config/production.yaml
```

编辑 `config/production.yaml` 修改配置：

```yaml
server:
  url: https://your-server.com
  encryption:
    enabled: true

browser:
  headless: true  # 生产环境建议启用无头模式

logging:
  level: INFO
  file: logs/ganoderma.log
```

### 5. 测试安装

运行示例程序测试安装是否成功：

```bash
python examples/basic_automation.py
```

## 运行方式

### 本地模式

不连接服务器，运行本地任务：

```bash
python -m ganoderma.main --local
```

### 服务器模式

连接到远程服务器：

```bash
python -m ganoderma.main -u username -p password
```

使用自定义配置：

```bash
python -m ganoderma.main -c config/production.yaml -u username -p password
```

设置轮询间隔：

```bash
python -m ganoderma.main -u username -p password --interval 30
```

### 作为服务运行

#### Linux系统（使用systemd）

创建服务文件 `/etc/systemd/system/ganoderma.service`:

```ini
[Unit]
Description=Ganoderma-Setaria Automation Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Ganoderma-Setaria
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python -m ganoderma.main -c config/production.yaml -u username -p password
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable ganoderma
sudo systemctl start ganoderma
```

查看状态：

```bash
sudo systemctl status ganoderma
```

查看日志：

```bash
sudo journalctl -u ganoderma -f
```

#### Windows系统（使用NSSM）

1. 下载NSSM: https://nssm.cc/download
2. 以管理员身份运行：

```cmd
nssm install Ganoderma
```

3. 在GUI中配置：
   - Path: `C:\path\to\python.exe`
   - Startup directory: `C:\path\to\Ganoderma-Setaria`
   - Arguments: `-m ganoderma.main -c config/production.yaml -u username -p password`

4. 启动服务：

```cmd
nssm start Ganoderma
```

## Docker部署

### 创建Dockerfile

```dockerfile
FROM python:3.9-slim

# 安装Chrome
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \
    && apt-get update && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "ganoderma.main", "-c", "config/production.yaml"]
```

### 构建和运行

```bash
# 构建镜像
docker build -t ganoderma-setaria .

# 运行容器
docker run -d \
  --name ganoderma \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/logs:/app/logs \
  -e USERNAME=your-username \
  -e PASSWORD=your-password \
  ganoderma-setaria
```

### 使用Docker Compose

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  ganoderma:
    build: .
    container_name: ganoderma-setaria
    restart: unless-stopped
    environment:
      - USERNAME=${USERNAME}
      - PASSWORD=${PASSWORD}
    volumes:
      - ./config:/app/config
      - ./logs:/app/logs
      - ./screenshots:/app/screenshots
    command: python -m ganoderma.main -c config/production.yaml
```

运行：

```bash
docker-compose up -d
```

## 安全配置

### 1. 加密密钥管理

不要在配置文件中硬编码密钥，使用环境变量：

```bash
export GANODERMA_ENCRYPTION_KEY="your-base64-encoded-key"
```

或使用密钥管理服务（如AWS KMS、Azure Key Vault）。

### 2. 认证凭据

使用环境变量存储敏感信息：

```bash
export GANODERMA_USERNAME="your-username"
export GANODERMA_PASSWORD="your-password"
```

### 3. HTTPS通讯

确保服务器配置使用HTTPS：

```yaml
server:
  url: https://your-server.com  # 使用HTTPS
```

### 4. 文件权限

限制配置文件和日志文件的访问权限：

```bash
chmod 600 config/production.yaml
chmod 700 logs/
```

## 监控和维护

### 日志监控

日志文件位置：`logs/ganoderma.log`

使用日志分析工具监控：

```bash
tail -f logs/ganoderma.log
```

### 性能监控

监控系统资源使用：

```bash
# CPU和内存
top -p $(pgrep -f ganoderma)

# 磁盘空间
df -h logs/ screenshots/
```

### 日志轮转

配置中已包含日志轮转设置：

```yaml
logging:
  max_size: 10485760  # 10MB
  backup_count: 5
```

或使用系统的logrotate（Linux）：

```
/path/to/logs/ganoderma.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

## 故障排查

### Chrome驱动问题

如果遇到Chrome驱动错误：

```bash
# 更新webdriver-manager缓存
python -c "from webdriver_manager.chrome import ChromeDriverManager; ChromeDriverManager().install()"
```

### 依赖问题

重新安装依赖：

```bash
pip install --force-reinstall -r requirements.txt
```

### 权限问题

确保运行用户有足够权限：

```bash
# 创建必要的目录
mkdir -p logs screenshots downloads

# 设置权限
chmod 755 logs screenshots downloads
```

## 更新升级

### 更新代码

```bash
git pull origin main
pip install -r requirements.txt
```

### 重启服务

```bash
# systemd
sudo systemctl restart ganoderma

# Docker
docker-compose restart
```

## 备份

定期备份重要数据：

```bash
# 备份配置
tar -czf backup-config-$(date +%Y%m%d).tar.gz config/

# 备份日志
tar -czf backup-logs-$(date +%Y%m%d).tar.gz logs/
```

## 支持

如遇问题，请：
1. 查看日志文件：`logs/ganoderma.log`
2. 检查系统资源
3. 提交Issue到GitHub仓库

## 许可证

MIT License
