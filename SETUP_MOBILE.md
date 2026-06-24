# 手机连接配置指南

## 方案：使用 ngrok 内网穿透（一站式部署）

### 第一步：下载安装 ngrok

1. 访问 https://ngrok.com/download
2. 下载 Windows 版本
3. 解压得到 `ngrok.exe`
4. 将其放在项目目录下或添加到系统 PATH

### 第二步：注册 ngrok 并获取 Token

1. 访问 https://ngrok.com 注册账号
2. 登录后在 Dashboard 获取 Authtoken
3. 配置 token：
   ```bash
   ngrok config add-authtoken YOUR_TOKEN_HERE
   ```

### 第三步：启动服务

**启动后端（包含前端）：**
```bash
cd personal-management-system/backend
set ANTHROPIC_API_KEY=sk-ant-yours
uvicorn app.main:app --port 8000
```

> 注意：后端会自动托管前端页面，无需单独启动前端

**启动 ngrok：**
```bash
ngrok http 8000
```

ngrok 会显示类似以下的公网地址：
```
 Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000
```

### 第四步：手机访问

1. 在手机浏览器打开：`https://abc123.ngrok-free.app/m`
2. 即可使用手机版 AI 对话界面

| 页面 | 地址 | 说明 |
|------|------|------|
| 手机AI对话 | `/m` | 全屏手机界面 |
| 电脑AI对话 | `/ai` | 桌面端界面 |
| 完整管理 | `/` | 桌面端仪表盘 |

## 注意事项

1. **免费版限制**：ngrok 免费版每次重启会更换地址，需要重新配置
2. **保持电脑开机**：手机访问时电脑必须运行服务和 ngrok
3. **国内访问**：ngrokfree.app 在国内访问可能较慢

## 国内替代方案

如果 ngrok 访问慢，可以使用国内穿透工具：

### natapp
1. 注册 https://natapp.cn
2. 购买免费隧道
3. 配置 config.ini 中的 authtoken
4. 运行 `./natapp`

### cpolar
1. 注册 https://www.cpolar.com
2. 下载客户端
3. 使用免费隧道

### frp (推荐，有公网服务器)
1. 下载 https://github.com/fatedier/frp/releases
2. 配置简单，稳定性好

## 常用命令

```bash
# 启动后端
cd personal-management-system/backend
uvicorn app.main:app --port 8000

# 启动 ngrok（另一个终端窗口）
ngrok http 8000

# 查看 ngrok 状态
ngrok status
```
