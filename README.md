# 小红书 + 百家号 全自动运营系统

基于 AI 热点的职场内容自动生成系统，每天自动抓取热点、生成小红书笔记和百家号文章。

## 项目结构

```
.
├── daily_run.py              # 每日一键运行入口
├── scripts/
│   ├── fetch_hotspots.py     # 热点抓取
│   ├── generate_content.py   # 内容生成框架（无AI）
│   └── generate_with_ai.py   # AI内容生成（调用Claude API）
├── output/
│   └── 2026-05-28/
│       ├── content_batch_2026-05-28.json   # 结构化数据
│       └── 发布包_2026-05-28.md             # 人类可读的发布内容
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API（已自动读取 Claude Code 配置）

系统会自动读取你的 Claude Code 配置中的 API Key 和 Base URL。

如需手动配置，设置环境变量：
```bash
set ANTHROPIC_AUTH_TOKEN=你的API密钥
set ANTHROPIC_BASE_URL=https://api.kimi.com/coding/
```

### 3. 每日运行

```bash
python daily_run.py
```

运行后会：
1. 自动抓取微博、知乎、百度、B站热榜
2. 筛选职场/打工人相关热点
3. 调用 AI 生成小红书笔记 + 百家号文章
4. 输出到 `output/日期/` 目录

### 4. 查看发布包

打开 `output/日期/发布包_日期.md`，直接复制内容到小红书/百家号发布。

## 发布时机建议

| 平台 | 最佳发布时间 | 频率 |
|------|------------|------|
| 小红书 | 上午 9-10 点，晚上 7-9 点 | 每天 2-3 条 |
| 百家号 | 上午 10-11 点，下午 2-4 点 | 每天 1-2 篇 |

## 进阶：设置定时自动运行（Windows）

1. 打开"任务计划程序"
2. 创建基本任务 → 每天 8:00 运行
3. 操作：启动程序 `pythonw.exe`
4. 参数：`C:\Users\MIAOMIAO\xiaohongshu-baijiahao\daily_run.py`

## 注意事项

- 热点抓取依赖公开 API，如遇抓取失败可多试几次
- AI 生成内容需要 API 调用，会产生费用
- 发布前建议人工检查内容，避免敏感话题
- 建议先手动发布几天测试效果，再考虑全自动

## 变现路径

1. **第一阶段（0-1个月）**：起号涨粉，无变现
2. **第二阶段（1-3个月）**：百家号流量分成
3. **第三阶段（3-6个月）**：小红书接商单 + 带货佣金
4. **第四阶段（6个月+）**：多账号矩阵，放大收益
