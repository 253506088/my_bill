# 个人账单管理系统

一个基于Flask的个人账单管理和数据分析系统，支持Excel文件上传和多维度数据可视化。

## 功能特点

- 📊 Excel账单批量上传
- 💾 MySQL数据持久化存储
- 📈 多维度数据可视化分析
- 📉 月度环比、年度同比分析
- 🎨 美观的中文界面

## 环境要求

- Python 3.9.21
- MySQL 5.7+

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt --proxy=127.0.0.1:7897
```

### 2. 配置数据库

确保MySQL服务运行在 `localhost:33007`，账号密码均为 `root`。

执行数据库初始化脚本：

```bash
mysql -h localhost -P 33007 -u root -p < database.sql
```

或者手动在MySQL中执行 `database.sql` 文件中的SQL语句。

### 3. 运行应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

## 使用说明

### 上传账单

1. 访问首页
2. 点击或拖拽Excel文件到上传区域
3. 支持同时上传多个文件
4. 点击"开始上传"按钮

### Excel格式要求

Excel文件应包含以下列（按顺序）：

| 列 | 字段名 | 说明 |
|---|---|---|
| A | 支出 | 支出金额 |
| B | 时间 | 时间范围 |
| C | 支出大类 | 支出类别（大类）|
| D | 支出小类 | 支出类别（小类）|
| E | 账户 | 支付账户 |
| F | 时间 | 交易时间 |
| G | 成员 | 成员信息 |
| H | 备注 | 备注信息 |

### 数据分析

上传完成后，系统会自动跳转到数据分析页面，展示：

- 总支出、总笔数、月均支出等统计信息
- 按月支出趋势图
- 月度环比分析
- 按年支出统计
- 年度同比分析
- 支出类别分布（饼图）
- 账户使用分布

## 项目结构

```
.
├── app.py              # Flask应用主文件
├── config.py           # 配置文件
├── db.py              # 数据库操作
├── excel_parser.py    # Excel解析模块
├── database.sql       # 数据库建表SQL
├── requirements.txt   # Python依赖
├── templates/         # HTML模板
│   ├── base.html     # 基础模板
│   ├── upload.html   # 上传页面
│   └── dashboard.html # 数据分析页面
└── uploads/          # 临时上传文件夹（自动创建）
```

## 技术栈

- 后端：Flask
- 数据库：MySQL + PyMySQL
- 数据处理：Pandas + openpyxl
- 数据可视化：Plotly.js
- 前端：HTML + CSS + JavaScript

## 注意事项

1. 确保MySQL服务正常运行且端口配置正确
2. 上传的Excel文件格式需要与示例保持一致
3. 首次使用需要先执行数据库初始化脚本
4. 上传文件大小限制为16MB

## 许可证

MIT License
