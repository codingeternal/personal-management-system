# QQ成语日报推送系统设置指南

## 系统功能
1. 每日自动推送5个成语（含释义和例句）
2. 每推送20个不同成语自动生成一份练习
3. 5分钟可完成的成语小测验

## 依赖环境
- Python 3.8+
- go-cqhttp 或 NoneBot2（QQ机器人框架）

## 设置步骤

### 1. 安装Python依赖
```bash
cd C:\Users\lx\personal-management-system\idiom_system
pip install python-docx requests
```

### 2. 配置QQ机器人

#### 方式一：使用 go-cqhttp（推荐）
1. 下载 go-cqhttp：https://github.com/Mrs4s/go-cqhttp
2. 运行后选择「正向HTTP」模式
3. 端口设置为 5700
4. 将 your_qq_id 替换为你的QQ号

#### 方式二：使用 NoneBot2
1. 安装 NoneBot2
2. 配置 CQHTTP 适配器
3. 设置反向HTTP地址

### 3. 修改配置
编辑 `daily_report.py`，找到并修改：
```python
qq_id = "你的QQ号"  # 替换为你的QQ号
```

### 4. 设置定时任务

#### Windows 任务计划程序
1. 打开「任务计划程序」
2. 创建基本任务
3. 触发器：每天早上8点
4. 操作：启动程序
   - 程序：`python.exe`完整路径
   - 参数：`C:\Users\lx\personal-management-system\idiom_system\daily_report.py`

#### 或使用 cron（WSL/Linux）
```bash
0 8 * * * python3 /mnt/c/Users/lx/personal-management-system/idiom_system/daily_report.py
```

### 5. 手动测试
```bash
python daily_report.py
```

## 文件结构
```
idiom_system/
├── daily_report.py      # 主程序
├── convert_to_word.py   # PDF转Word
├── idioms_data.py       # 成语数据
├── setup_guide.md       # 本设置指南
└── data/
    ├── progress.json    # 学习进度（自动生成）
    └── daily_report.json # 每日报告（自动生成）
```

## 手动转换Word
```bash
python convert_to_word.py
```
