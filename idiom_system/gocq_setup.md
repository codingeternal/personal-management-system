# go-cqhttp QQ机器人配置指南

## 一、下载 go-cqhttp

1. 访问 releases 页面：https://github.com/Mrs4s/go-cqhttp/releases
2. 下载最新版本（Windows系统下载 `.exe` 文件）
3. 将下载的 `go-cqhttp.exe` 放到 `C:\Users\lx\personal-management-system\idiom_system\gocq\` 目录下

## 二、首次运行配置

1. 双击运行 `go-cqhttp.exe`
2. 选择「正向HTTP」模式（输入 3）并回车
3. 关闭程序（窗口右上角 X）
4. 目录下会自动生成 `config.yml` 配置文件

## 三、配置账号

用记事本打开 `config.yml`，修改：

```yaml
account:
  uin: 123456789           # 改成你的机器人QQ号
  password: "你的密码"     # 改成你的密码
```

## 四、启动机器人

1. 双击 `go-cqhttp.exe` 运行
2. 看到 `HTTP服务已启动: 127.0.0.1:5700` 表示成功
3. **保持这个窗口运行**（最小化即可）

## 五、修改日报系统配置

编辑 `daily_report.py`，找到：
```python
qq_id = "你接收消息的QQ号"  # ← 改成你的QQ号（你自己接收消息的号）
```

## 六、测试发送

```bash
cd C:\Users\lx\personal-management-system\idiom_system
python daily_report.py
```

如果机器人QQ和 go-cqhttp 都正常运行，你应该能收到消息。

---

## 常见问题

### Q: 登录失败，提示验证码？
A: 首次登录需要在 go-cqhttp 窗口输入验证码，按提示操作即可。

### Q: 不想用密码登录？
A: 可以在 config.yml 中使用 `password: ""` 然后运行后扫码登录。

### Q: 如何后台运行？
A: Windows 可用 `nssm` 将 go-cqhttp 注册为服务，或使用 `node-windows` 等工具。

### Q: 每天都要手动运行吗？
A: 可以设置 Windows 任务计划程序开机自动运行 `go-cqhttp.exe`，以及每日定时运行 `daily_report.py`。
