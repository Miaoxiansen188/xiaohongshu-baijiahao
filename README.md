# 小红书 + 百家号 全自动运营系统

基于 AI 热点的职场内容自动生成系统，每天自动抓取热点、生成小红书笔记和百家号文章，并自动生成封面图。

## 项目结构

```
.
├── daily_run.py              # 每日一键运行入口
├── setup_schedule.py         # Windows 定时任务配置
├── scripts/
│   ├── fetch_hotspots.py     # 热点抓取（微博/知乎/百度/B站）
│   ├── generate_content.py   # 内容生成框架（无AI）
│   ├── generate_with_ai.py   # AI内容生成（Claude API）
│   ├── generate_images.py    # 封面图生成（SiliconFlow）
│   └── notify.py             # 微信推送通知（Server酱）
├── output/
│   └── 2026-05-28/
│       ├── images/           # AI生成的封面图
│       ├── content_batch_2026-05-28.json
│       └── 发布包_2026-05-28.md
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

系统自动读取 `.claude/settings.json` 或环境变量。需配置以下 Key：

| 配置项 | 用途 | 获取地址 |
|--------|------|----------|
| `ANTHROPIC_AUTH_TOKEN` | AI 内容生成 | Claude Code 已配置 |
| `ANTHROPIC_BASE_URL` | API 地址 | 默认 Kimi API |
| `SILICONFLOW_API_KEY` | 封面图生成 | https://siliconflow.cn |
| `SERVERCHAN_SENDKEY` | 微信通知 (可选) | https://sct.ftqq.com |

在 `.claude/settings.json` 中添加：
```json
{
  "env": {
    "SILICONFLOW_API_KEY": "sk-你的密钥",
    "SERVERCHAN_SENDKEY": "SCT你的SendKey"
  }
}
```

### 3. 每日运行

```bash
python daily_run.py
```

运行后会：
1. 自动抓取微博、知乎、百度、B站热榜
2. 筛选职场/打工人相关热点
3. 调用 AI 生成小红书笔记 + 百家号文章
4. 调用 AI 生成封面图
5. 输出到 `output/日期/` 目录
6. 推送微信通知

### 4. 设置自动运行（可选）

```bash
python setup_schedule.py
```

一键配置 Windows 任务计划，每天早 8:00 自动运行。

如需手动设置：
1. 打开"任务计划程序"
2. 创建基本任务 → 每天 8:00 运行
3. 操作：启动程序 `pythonw.exe`
4. 参数：`C:\Users\MIAOMIAO\xiaohongshu-baijiahao\daily_run.py`

### 5. 查看发布包

打开 `output/日期/发布包_日期.md`，可直接复制内容到小红书/百家号发布。

## 发布时机建议

| 平台 | 最佳发布时间 | 频率 |
|------|------------|------|
| 小红书 | 上午 9-10 点，晚上 7-9 点 | 每天 2-3 条 |
| 百家号 | 上午 10-11 点，下午 2-4 点 | 每天 1-2 篇 |

## 注意事项

- 热点抓取依赖公开 API，如遇抓取失败可多试几次
- AI 生成内容需要 API 调用，会产生费用
- 封面图依赖 SiliconFlow API（新用户免费 200 积分）
- 发布前建议人工检查内容，避免敏感话题
- 建议先手动发布几天测试效果，再考虑全自动

## 变现路径

1. **第一阶段（0-1个月）**：起号涨粉，无变现
2. **第二阶段（1-3个月）**：百家号流量分成
3. **第三阶段（3-6个月）**：小红书接商单 + 带货佣金
4. **第四阶段（6个月+）**：多账号矩阵，放大收益
